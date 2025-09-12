from __future__ import annotations
import logging
from sqlalchemy.exc import IntegrityError
from .rss import SOURCES, fetch_source
from app.models import Article

log = logging.getLogger("scraper")
if not log.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def insert_items(session, items):
    inserted = 0
    skipped = 0
    for it in items:
        url = it.get("url")
        if not url:
            skipped += 1
            continue
        art = Article(
            title=it.get("title") or "(senza titolo)",
            url=url,
            source=it.get("source"),
            published_date=it.get("published_date"),
            summary=it.get("summary"),
            content=it.get("content"),
        )
        session.add(art)
        try:
            session.flush()  # prova a inserire
            inserted += 1
        except IntegrityError:
            session.rollback()  # duplicato (UNIQUE url)
            skipped += 1
    return inserted, skipped

def run_scrape(session):
    total_inserted = 0
    total_skipped = 0
    for src in SOURCES:
        try:
            log.info("Scraping %s", src["name"])
            items = fetch_source(src)
            ins, sk = insert_items(session, items)
            total_inserted += ins
            total_skipped += sk
            log.info("Fonte %s: +%d, skip %d", src["name"], ins, sk)
        except Exception as e:
            log.warning("Errore su %s: %s", src["name"], e)
    return {"inserted": total_inserted, "skipped": total_skipped}
