from __future__ import annotations
import logging
from sqlalchemy.exc import IntegrityError
from .rss import SOURCES, fetch_source
from app.models import Article

log = logging.getLogger("scraper") # logger per questo modulo
if not log.handlers:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s") # base config

def insert_items(session, items): # inserisce articoli nel DB, ritorna (inseriti, saltati)
    inserted = 0
    skipped = 0
    for it in items:
        url = it.get("url") # URL è obbligatorio
        if not url:
            skipped += 1 # salta articoli senza URL
            continue
        art = Article(
            title=it.get("title") or "(senza titolo)", 
            url=url,
            source=it.get("source"),
            published_date=it.get("published_date"),
            summary=it.get("summary"),
            content=it.get("content"),
        )
        session.add(art) # aggiunge alla sessione
        try:
            session.flush()  # prova a inserire
            inserted += 1 # successo
        except IntegrityError:
            session.rollback()  # duplicato (UNIQUE url)
            skipped += 1 # salta
    return inserted, skipped # ritorna conteggi

def run_scrape(session): # funzione principale per eseguire lo scraping
    total_inserted = 0
    total_skipped = 0
    for src in SOURCES:
        try:
            log.info("Scraping %s", src["name"]) # log inizio
            items = fetch_source(src) # fetcha e parsea la fonte
            ins, sk = insert_items(session, items) # inserisce nel DB
            total_inserted += ins 
            total_skipped += sk
            log.info("Fonte %s: +%d, skip %d", src["name"], ins, sk) # log risultati
        except Exception as e: # cattura errori generici
            log.warning("Errore su %s: %s", src["name"], e) # log errore
    return {"inserted": total_inserted, "skipped": total_skipped} # ritorna totali
