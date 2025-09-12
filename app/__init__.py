from flask import Flask
from .config import Config
from .db import init_app as init_db

def create_app(config_class: type[Config] | None = None):
    from flask_apscheduler import APScheduler
    import os

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class or Config)

    # DB
    init_db(app)

    # Blueprints
    from .web import bp as web_bp
    app.register_blueprint(web_bp)

    from .api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix="/api")

    # --- Scheduler ---------------------------------------------------------
    app.config.setdefault("SCHEDULER_API_ENABLED", False)

    scheduler = APScheduler()
    scheduler.init_app(app)

    from app.scraper.runner import run_scrape

    @scheduler.task("interval", id="scrape_job", minutes=30)
    def scheduled_job():
        from app.db import get_session
        session = get_session()
        try:
            res = run_scrape(session)
            session.commit()
            app.logger.info("Scheduler scrape: %s", res)
        except Exception as e:
            session.rollback()
            app.logger.warning("Scheduler error: %s", e)

    # Evita doppio avvio in debug (reloader)
    if not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        scheduler.start()
    # ----------------------------------------------------------------------

    return app
