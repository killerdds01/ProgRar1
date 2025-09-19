# 📰 News Scraper & Aggregator (modulare)

Una web-app Flask che esegue scraping da più fonti (RSS), salva in SQLite, espone API JSON e mostra statistiche base.

---

## ✅ Requisiti

- Python 3.10+
- Ambiente virtuale attivo (venv o conda)
- Librerie:
  - Flask
  - SQLAlchemy
  - requests
  - beautifulsoup4 (**bs4**)
  - lxml (parser XML)
  - Flask-APScheduler (opzionale per scheduler)

---

## ⚙️ Setup rapido

```bash
# 1. Crea ed attiva virtualenv
python -m venv venv
# Linux/Mac:
source venv/bin/activate
# Windows PowerShell:
venv\Scripts\activate

# 2. Installa dipendenze
pip install -r requirements.txt

# 3. Inizializza DB (crea le tabelle)
python -c "from app import create_app; from app.db import create_all; app=create_app(); create_all(); print('DB pronto')"

# 4. Avvia il server
# Metodo 1 (consigliato):
python manage.py

# Metodo 2 (flask run):
# su PowerShell:
$env:FLASK_APP = "manage.py"
python -m flask run


app/
├── __init__.py        # application factory + (opz.) APScheduler
├── config.py          # Config (SECRET_KEY, DATABASE_URL, PER_PAGE_DEFAULT)
├── db.py              # Engine + SessionLocal (scoped_session) + teardown
├── models.py          # SQLAlchemy models (Article)
├── scraper/
│   ├── __init__.py
│   ├── rss.py         # fetch & parse RSS + rispetto robots/delay
│   └── runner.py      # orchestratore run_scrape() + insert con dedup
├── web/
│   ├── __init__.py    # blueprint web
│   ├── routes.py      # / , /scrape , /article/<id>
│   └── templates/     # layout/index/detail
└── api/
    ├── __init__.py    # blueprint api
    └── routes.py      # /api/articles , /api/stats

Application Factory: create_app in app/__init__.py crea e configura l’app Flask.
-Blueprint: web (HTML) e api (JSON) separano UI e API.
-DB: SQLAlchemy + SQLite (vincolo UNIQUE su url per dedup).
-Scraper: rss.py usa BeautifulSoup (parser XML con fallback HTML) per leggere feed RSS e rispetta robots.txt + Crawl-delay.
-Scheduler: APScheduler (opz.) avvia run_scrape ogni N minuti.
-Front-end: Chart.js per il grafico “articoli per fonte”.

Funzionalità
-Scraping da più fonti (ANSA, BBC, The Guardian).
-Rispetto robots.txt: controllo can_fetch e Crawl-delay.
-Salvataggio su DB SQL con dedup su url.
-Ricerca e filtri: keyword, fonte, intervallo date.
-UI: lista articoli + grafico per fonte.
-API REST: GET /api/articles e GET /api/stats.
-Scheduler opzionale per scraping periodico.

Nota sui feed RSS e date
-I feed RSS delle fonti generalmente contengono solo articoli recenti (ultimi giorni o settimane).
 Non garantiscono articoli storici di anni fa.
-Se un item ha <pubDate> vecchio ed è nel feed, l’app lo inserisce con quella data.
-Se il feed non fornisce pubDate, salviamo published_date=None (non filtrabile per data).
-Se vuoi mostrare solo articoli entro un limite temporale (es. ultimi 30 giorni) puoi aggiungere un filtro di default nel codice (es. Article.published_date >= oggi - 30 giorni).

API
GET /api/articles
Parametri query:
-q → keyword (titolo/summary/content)
-source → filtro per fonte
-from → data minima (YYYY-MM-DD)
-to → data massima (YYYY-MM-DD)
-page, per_page → paginazione

{
  "page": 1,
  "per_page": 20,
  "total": 123,
  "items": [
    {"id":1,"title":"...","url":"...","source":"BBC","published_date":"2025-09-10T12:34:56",...}
  ]
}

GET /api/stats
Restituisce conteggio articoli per fonte e ultimi articoli inseriti:
{
  "by_source": {"BBC":10,"ANSA":5},
  "latest": [ {...}, {...} ]
}

Aggiungere una nuova fonte
In app/scraper/rss.py, aggiungi in SOURCES:

{"name": "NYTimes", "url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "type": "rss"}

Salva, riavvia l’app, clicca Avvia scraping