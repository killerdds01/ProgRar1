from flask import Flask
from .config import Config
from .db import init_app as init_db

def create_app(config_class: type[Config] | None = None): #pattern che restituisce un’istanza app configurata
    from flask_apscheduler import APScheduler
    import os

    app = Flask(__name__, instance_relative_config=True)#crea l’app Flask
    app.config.from_object(config_class or Config) #carica la configurazione

    # DB
    init_db(app) #inizializza il database

    # Blueprints
    from .web import bp as web_bp #importa il blueprint web
    app.register_blueprint(web_bp) #registra il blueprint web

    from .api import bp as api_bp #importa il blueprint api
    app.register_blueprint(api_bp, url_prefix="/api") #registra il blueprint api con prefisso /api

    # --- Scheduler ---------------------------------------------------------
    app.config.setdefault("SCHEDULER_API_ENABLED", False) #disabilita l’API dello scheduler

    scheduler = APScheduler() #crea l’istanza dello scheduler
    scheduler.init_app(app) #inizializza lo scheduler con l’app

    from app.scraper.runner import run_scrape #importa la funzione di scraping

    @scheduler.task("interval", id="scrape_job", minutes=30) #definisce un task schedulato ogni 30 minuti
    def scheduled_job(): 
        from app.db import get_session #importa la funzione per ottenere una sessione DB
        session = get_session() #ottiene una sessione DB
        try: #esegue lo scraping e gestisce commit/rollback
            res = run_scrape(session)
            session.commit()
            app.logger.info("Scheduler scrape: %s", res)
        except Exception as e:
            session.rollback()
            app.logger.warning("Scheduler error: %s", e)

    # Evita doppio avvio in debug (reloader)
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true": #avvia lo scheduler solo se non è in debug o se è il processo principale
        scheduler.start()
    # ----------------------------------------------------------------------

    return app #restituisce l’istanza app
