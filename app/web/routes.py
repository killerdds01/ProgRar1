from datetime import datetime
from flask import render_template, request, redirect, url_for, flash
from . import bp
from app.db import get_session
from app.models import Article
from app.scraper.runner import run_scrape
from app.config import Config

@bp.route('/') 
def index(): # pagina principale con lista articoli
    session = get_session() # ottiene sessione DB
    q = request.args.get('q', '').strip() # filtri di ricerca
    source = request.args.get('source', '').strip() 
    date_from = request.args.get('from', '').strip()
    date_to = request.args.get('to', '').strip()
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', Config.PER_PAGE_DEFAULT)) # articoli per pagina

    query = session.query(Article) # query base
    if q:
        like = f'%{q}%' # pattern per LIKE
        query = query.filter( 
            (Article.title.ilike(like)) | 
            (Article.summary.ilike(like)) |
            (Article.content.ilike(like))
        )
    if source:
        query = query.filter(Article.source == source) # filtro per fonte

    def parse_date(d): # converte stringa in datetime, ritorna None se fallisce
        if not d:
            return None
        try:
            return datetime.fromisoformat(d) # ISO-8601
        except ValueError:
            return None

    pf = parse_date(date_from); pt = parse_date(date_to) # filtri data
    if pf: query = query.filter(Article.published_date >= pf) # da data
    if pt: query = query.filter(Article.published_date <= pt) # a data

    query = query.order_by(Article.published_date.desc().nullslast(), Article.id.desc()) # ordina
    total = query.count() # conteggio totale per paginazione
    articles = query.offset((page-1)*per_page).limit(per_page).all() # articoli per pagina

    # stats semplici per grafico
    by_source = {} # conteggio articoli per fonte
    for src, _id in session.query(Article.source, Article.id).all(): # tutti gli articoli
        by_source[src] = by_source.get(src, 0) + 1 # conta

    sources_list = [row[0] for row in session.query(Article.source).distinct().all()] # fonti distinte

    return render_template('index.html',
        articles=articles, page=page, per_page=per_page, total=total,
        q=q, source=source, date_from=date_from, date_to=date_to,
        by_source=by_source, sources_list=sources_list) # render template

@bp.route('/scrape', methods=['POST']) # endpoint per avviare lo scraping
def scrape():
    session = get_session() # ottiene sessione DB
    try:
        res = run_scrape(session) # esegue lo scraping
        session.commit() # commit se tutto ok
        flash(f"Scraping completato: {res['inserted']} nuovi, {res['skipped']} duplicati.", "success") # messaggio successo
    except Exception as e: # cattura errori generici
        session.rollback()
        flash(f"Errore nello scraping: {e}", "danger")
    return redirect(url_for('web.index')) 

@bp.route('/article/<int:article_id>') # dettaglio articolo
def article_detail(article_id): # mostra dettaglio di un articolo
    session = get_session() # ottiene sessione DB
    article = session.get(Article, article_id) # ottiene articolo per ID
    if not article:
        return ('Not found', 404) # 404 se non trovato
    return render_template('detail.html', article=article) # render template
