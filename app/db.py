from __future__ import annotations
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

# Questi oggetti verranno inizializzati in init_app
engine = None 
SessionLocal = None

def init_app(app: Flask): #inizializza il database con l’app Flask
    global engine, SessionLocal 
    engine = create_engine(app.config["DATABASE_URL"], echo=False, future=True) #crea il motore del database
    SessionLocal = scoped_session( 
        sessionmaker(bind=engine, autoflush=False, autocommit=False) #crea una sessione DB thread-safe
    )

    @app.teardown_appcontext #chiude la sessione DB alla fine di ogni richiesta
    def remove_session(*args, **kwargs):
        if SessionLocal is not None:
            SessionLocal.remove()

def get_session(): #ottiene una nuova sessione DB
    return SessionLocal()

def create_all(): #crea tutte le tabelle del database
    from .models import Base # import lazy per evitare cicli
    Base.metadata.create_all(engine) #crea tutte le tabelle definite nei modelli