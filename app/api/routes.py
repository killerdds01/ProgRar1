from datetime import datetime
from flask import request, jsonify
from . import bp
from app.db import get_session
from app.models import Article
from app.config import Config

@bp.get('/articles') # apre sessione per la query
def api_articles():
    session = get_session() # ottiene la sessione del db
    q = request.args.get('q', '').strip() # prende i parametri della query
    source = request.args.get('source', '').strip()
    date_from = request.args.get('from', '').strip()
    date_to = request.args.get('to', '').strip()
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', Config.PER_PAGE_DEFAULT))

    query = session.query(Article)
    if q:
        like = f'%{q}%' # filtro per ricerca
        query = query.filter(
            (Article.title.ilike(like)) |
            (Article.summary.ilike(like)) |
            (Article.content.ilike(like))
        )
    if source:
        query = query.filter(Article.source == source) # filtro per source

    def parse_date(d): # funzione per convertire stringa in data
        if not d: return None # se d è vuoto ritorna None
        try: return datetime.fromisoformat(d) # altrimenti converte in data
        except ValueError: return None # se non riesce ritorna None

    pf = parse_date(date_from); pt = parse_date(date_to) # converte le date
    if pf: query = query.filter(Article.published_date >= pf) # filtro per data da
    if pt: query = query.filter(Article.published_date <= pt) # filtro per data a

    query = query.order_by(Article.published_date.desc().nullslast(), Article.id.desc()) # ordina per data pubblicazione e id
    total = query.count() # conta il numero totale di articoli
    articles = query.offset((page-1)*per_page).limit(per_page).all() # paginazione
    return jsonify({
        'page': page, 'per_page': per_page, 'total': total, 
        'items': [a.to_dict() for a in articles] # converte gli articoli in dizionari
    })

@bp.get('/stats') # apre sessione per la query
def stats(): # funzione per le statistiche
    session = get_session() # ottiene la sessione del db
    rows = session.execute("SELECT source, COUNT(*) as c FROM articles GROUP BY source ORDER BY c DESC").all() # esegue la query
    by_source = {r[0]: r[1] for r in rows} # crea un dizionario con i risultati
    latest = session.query(Article).order_by(Article.scraped_at.desc()).limit(10).all() # prende gli ultimi 10 articoli
    return jsonify({'by_source': by_source, 'latest': [a.to_dict() for a in latest]}) # converte in dizionari e ritorna i risultati
