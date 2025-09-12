from datetime import datetime
from flask import render_template, request, redirect, url_for, flash
from . import bp
from app.db import get_session
from app.models import Article
from app.scraper.runner import run_scrape
from app.config import Config

@bp.route('/')
def index():
    session = get_session()
    q = request.args.get('q', '').strip()
    source = request.args.get('source', '').strip()
    date_from = request.args.get('from', '').strip()
    date_to = request.args.get('to', '').strip()
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', Config.PER_PAGE_DEFAULT))

    query = session.query(Article)
    if q:
        like = f'%{q}%'
        query = query.filter(
            (Article.title.ilike(like)) |
            (Article.summary.ilike(like)) |
            (Article.content.ilike(like))
        )
    if source:
        query = query.filter(Article.source == source)

    def parse_date(d):
        if not d:
            return None
        try:
            return datetime.fromisoformat(d)
        except ValueError:
            return None

    pf = parse_date(date_from); pt = parse_date(date_to)
    if pf: query = query.filter(Article.published_date >= pf)
    if pt: query = query.filter(Article.published_date <= pt)

    query = query.order_by(Article.published_date.desc().nullslast(), Article.id.desc())
    total = query.count()
    articles = query.offset((page-1)*per_page).limit(per_page).all()

    # stats semplici per grafico
    by_source = {}
    for src, _id in session.query(Article.source, Article.id).all():
        by_source[src] = by_source.get(src, 0) + 1

    sources_list = [row[0] for row in session.query(Article.source).distinct().all()]

    return render_template('index.html',
        articles=articles, page=page, per_page=per_page, total=total,
        q=q, source=source, date_from=date_from, date_to=date_to,
        by_source=by_source, sources_list=sources_list)

@bp.route('/scrape', methods=['POST'])
def scrape():
    session = get_session()
    try:
        res = run_scrape(session)
        session.commit()
        flash(f"Scraping completato: {res['inserted']} nuovi, {res['skipped']} duplicati.", "success")
    except Exception as e:
        session.rollback()
        flash(f"Errore nello scraping: {e}", "danger")
    return redirect(url_for('web.index'))

@bp.route('/article/<int:article_id>')
def article_detail(article_id):
    session = get_session()
    article = session.get(Article, article_id)
    if not article:
        return ('Not found', 404)
    return render_template('detail.html', article=article)
