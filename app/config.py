import os

class Config: #classe di configurazione
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key") #chiave segreta per sessioni e sicurezza
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///news.db") #URL del database
    PER_PAGE_DEFAULT = int(os.environ.get("PER_PAGE", 20)) #numero di elementi per pagina