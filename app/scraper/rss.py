from __future__ import annotations
from typing import List, Dict, Any
from urllib import robotparser
from urllib.parse import urlparse
import time
import requests
from bs4 import BeautifulSoup

HEADERS = { # identificazione bot
    "User-Agent": "NewsScraperBot/1.0 (+contact: you@example.com)",
    "Accept": "application/rss+xml, application/xml;q=0.9, */*;q=0.8",
}

# ≥ 2 fonti come da requisito: ANSA + BBC + The Guardian
SOURCES: List[Dict[str, Any]] = [
    {"name": "ANSA", "url": "https://www.ansa.it/sito/notizie/topnews/topnews_rss.xml", "type": "rss"},
    {"name": "BBC", "url": "https://feeds.bbci.co.uk/news/world/rss.xml", "type": "rss"},
    {"name": "The Guardian", "url": "https://www.theguardian.com/world/rss", "type": "rss"},
]

DEFAULT_DELAY = 1.5  # secondi se robots non specifica Crawl-delay

def _robots_url(base: str) -> str: # dato un URL, ritorna l'URL di robots.txt del dominio
    parsed = urlparse(base) # analizza l'URL
    return f"{parsed.scheme}://{parsed.netloc}/robots.txt" # costruisce l'URL di robots.txt

def _respect_robots(feed_url: str) -> float: # determina se possiamo fetchare e quale delay rispettare
    """
    Ritorna il delay (Crawl-delay) da rispettare per il dominio del feed.
    Se non disponibile, usa DEFAULT_DELAY. Se il feed non è permesso → solleva RuntimeError.
    """
    rp = robotparser.RobotFileParser() # parser per robots.txt
    try: # scarica robots; se non accessibile, fallback al delay default
        rp.set_url(_robots_url(feed_url))
        rp.read()
    except Exception:
        # se robots non accessibile, applichiamo comunque un delay
        return DEFAULT_DELAY

    can = rp.can_fetch(HEADERS["User-Agent"], feed_url) # verifica se è permesso fetchare
    if not can: # se non permesso, solleva errore
        raise RuntimeError(f"robots.txt vieta il fetch: {feed_url}") 

    # `RobotFileParser` non espone crawl-delay; alcune librerie sì.
    # facciamo una semplice richiesta HTTP per leggerlo a mano.
    delay = DEFAULT_DELAY
    try:
        import requests as _req 
        r = _req.get(_robots_url(feed_url), headers=HEADERS, timeout=10) 
        if r.ok:
            for line in r.text.splitlines(): 
                line_l = line.strip().lower() # ignora spazi e case
                if line_l.startswith("crawl-delay"):
                    # es: Crawl-delay: 10
                    try:
                        delay = float(line_l.split(":")[1].strip()) # prende il numero dopo i due punti 
                        break
                    except Exception:
                        pass
    except Exception:
        pass
    return max(delay, DEFAULT_DELAY) # assicura un delay minimo

def parse_rss(xml_text: str, source_name: str):
    # prova parser XML; se manca lxml, ripiega su html.parser
    try:
        soup = BeautifulSoup(xml_text, "xml") # richiede lxml
    except Exception:
        soup = BeautifulSoup(xml_text, "html.parser") # built-in, ma meno preciso

    items = [] # lista di articoli estratti
    for item in soup.find_all("item"):
        title = (item.title.text or "").strip() if item.title else None # titolo è obbligatorio
        link = (item.link.text or "").strip() if item.link else None # link è obbligatorio 
        description = (item.description.text or "").strip() if item.description else None # opzionale

        # pubDate è opzionale e di formati vari: lo lasciamo None (verrà usata scraped_at)
        # content: spesso in <content:encoded>, ma non sempre
        items.append({
            "title": title or "(senza titolo)",
            "url": link,
            "source": source_name,
            "published_date": None,
            "summary": description,
            "content": None,
        })
    return items # lista di dizionari

def fetch_source(src: Dict[str, Any]) -> list[dict]: # fetcha e parsea una singola fonte
    delay = _respect_robots(src["url"]) # rispetta robots.txt
    resp = requests.get(src["url"], headers=HEADERS, timeout=20) # fetcha il feed
    resp.raise_for_status() # solleva errore se non 200 OK
    if src["type"] == "rss": 
        items = parse_rss(resp.text, src["name"]) # parsea RSS
    else:
        items = [] 
    # rispetta il delay per la prossima richiesta al *dominio* (semplice ma efficace)
    time.sleep(delay) 
    return items # ritorna lista di articoli come dizionari
