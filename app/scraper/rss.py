from __future__ import annotations
from typing import List, Dict, Any
from urllib import robotparser
from urllib.parse import urlparse
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {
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

def _robots_url(base: str) -> str:
    parsed = urlparse(base)
    return f"{parsed.scheme}://{parsed.netloc}/robots.txt"

def _respect_robots(feed_url: str) -> float:
    """
    Ritorna il delay (Crawl-delay) da rispettare per il dominio del feed.
    Se non disponibile, usa DEFAULT_DELAY. Se il feed non è permesso → solleva RuntimeError.
    """
    rp = robotparser.RobotFileParser()
    try:
        rp.set_url(_robots_url(feed_url))
        rp.read()
    except Exception:
        # Se robots non accessibile, applichiamo comunque un delay prudente
        return DEFAULT_DELAY

    can = rp.can_fetch(HEADERS["User-Agent"], feed_url)
    if not can:
        raise RuntimeError(f"robots.txt vieta il fetch: {feed_url}")

    # `RobotFileParser` non espone crawl-delay; alcune librerie sì.
    # Proviamo a leggerlo in modo grezzo:
    delay = DEFAULT_DELAY
    try:
        import requests as _req
        r = _req.get(_robots_url(feed_url), headers=HEADERS, timeout=10)
        if r.ok:
            for line in r.text.splitlines():
                line_l = line.strip().lower()
                if line_l.startswith("crawl-delay"):
                    # es: Crawl-delay: 10
                    try:
                        delay = float(line_l.split(":")[1].strip())
                        break
                    except Exception:
                        pass
    except Exception:
        pass
    return max(delay, DEFAULT_DELAY)

def parse_rss(xml_text: str, source_name: str):
    # prova parser XML; se manca lxml, ripiega su html.parser
    try:
        soup = BeautifulSoup(xml_text, "xml")
    except Exception:
        soup = BeautifulSoup(xml_text, "html.parser")

    items = []
    for item in soup.find_all("item"):
        title = (item.title.text or "").strip() if item.title else None
        link = (item.link.text or "").strip() if item.link else None
        description = (item.description.text or "").strip() if item.description else None

        # pubDate è opzionale e di formati vari: lo lasciamo None (verrà usata scraped_at)
        items.append({
            "title": title or "(senza titolo)",
            "url": link,
            "source": source_name,
            "published_date": None,
            "summary": description,
            "content": None,
        })
    return items

def fetch_source(src: Dict[str, Any]) -> list[dict]:
    delay = _respect_robots(src["url"])
    resp = requests.get(src["url"], headers=HEADERS, timeout=20)
    resp.raise_for_status()
    if src["type"] == "rss":
        items = parse_rss(resp.text, src["name"])
    else:
        items = []
    # rispetta il delay per la prossima richiesta al *dominio* (semplice ma efficace)
    time.sleep(delay)
    return items
