from datetime import datetime
from flask import request, jsonify
from . import bp
from app.db import get_session
from app.models import Article
from app.config import Config

@bp.get('/articles')
def api_articles():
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
        if not d: return None
        try: return datetime.fromisoformat(d)
        except ValueError: return None

    pf = parse_date(date_from); pt = parse_date(date_to)
    if pf: query = query.filter(Article.published_date >= pf)
    if pt: query = query.filter(Article.published_date <= pt)

    query = query.order_by(Article.published_date.desc().nullslast(), Article.id.desc())
    total = query.count()
    articles = query.offset((page-1)*per_page).limit(per_page).all()
    return jsonify({
        'page': page, 'per_page': per_page, 'total': total,
        'items': [a.to_dict() for a in articles]
    })

@bp.get('/stats')
def stats():
    session = get_session()
    rows = session.execute("SELECT source, COUNT(*) as c FROM articles GROUP BY source ORDER BY c DESC").all()
    by_source = {r[0]: r[1] for r in rows}
    latest = session.query(Article).order_by(Article.scraped_at.desc()).limit(10).all()
    return jsonify({'by_source': by_source, 'latest': [a.to_dict() for a in latest]})
