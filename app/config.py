import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///news.db")
    PER_PAGE_DEFAULT = int(os.environ.get("PER_PAGE", 20))