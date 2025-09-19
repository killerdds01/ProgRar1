from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Integer, Text, DateTime, UniqueConstraint
from datetime import datetime


Base = declarative_base() #classe da cui erediteranno i modelli


class Article(Base): #modello per gli articoli
    __tablename__ = "articles"
    __table_args__ = (
    UniqueConstraint('url', name='uq_articles_url'),
    )

    #definizione delle colonne della tabella
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500))
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    source: Mapped[str] = mapped_column(String(100))
    published_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    sentiment: Mapped[str | None] = mapped_column(String(20), nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


    def to_dict(self): #metodo per convertire l'istanza in un dizionario, converte datetime in ISO-8601
        return {
        "id": self.id,
        "title": self.title,
        "url": self.url,
        "source": self.source,
        "published_date": self.published_date.isoformat() if self.published_date else None,
        "summary": self.summary,
        "content": self.content,
        "sentiment": self.sentiment,
        "scraped_at": self.scraped_at.isoformat() if self.scraped_at else None,
    }