from __future__ import annotations
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

# Questi oggetti verranno inizializzati in init_app
engine = None
SessionLocal = None

def init_app(app: Flask):
    global engine, SessionLocal
    engine = create_engine(app.config["DATABASE_URL"], echo=False, future=True)
    SessionLocal = scoped_session(
        sessionmaker(bind=engine, autoflush=False, autocommit=False)
    )

    @app.teardown_appcontext
    def remove_session(*args, **kwargs):
        if SessionLocal is not None:
            SessionLocal.remove()

def get_session():
    return SessionLocal()

def create_all():
    from .models import Base # import lazy per evitare cicli
    Base.metadata.create_all(engine)