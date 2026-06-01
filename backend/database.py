"""
Module de base de données — Modèles SQLAlchemy et gestion des sessions.

Définit les tables `products` et `reviews` ainsi que les fonctions
utilitaires pour initialiser la BDD et obtenir une session.
La configuration (URL de connexion) est chargée depuis le fichier .env
via le module config.
"""

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime, timezone

from .config import settings


# ---------------------------------------------------------------------------
# Moteur et session SQLAlchemy
# ---------------------------------------------------------------------------

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# ---------------------------------------------------------------------------
# Modèles
# ---------------------------------------------------------------------------

class Product(Base):
    """Produit ou service auquel les avis sont associés.

    Attributes:
        id: Identifiant unique auto-incrémenté.
        name: Nom du produit (unique, max 150 caractères).
        description: Description libre du produit.
        created_at: Date de création (UTC).
        reviews: Relation vers les avis associés.
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    reviews = relationship("Review", back_populates="product")


class Review(Base):
    """Avis client provenant de différentes sources.

    Attributes:
        id: Identifiant unique auto-incrémenté.
        source: Canal d'origine (WhatsApp, Email, Facebook, Google, Twitter).
        text: Contenu textuel de l'avis.
        sentiment: Résultat de l'analyse (Positif, Négatif, Neutre).
        score: Intensité du sentiment sur une échelle de 1 à 5.
        confidence: Indice de confiance du modèle IA (0.0 à 1.0).
        keywords: Mots-clés extraits, séparés par des virgules.
        themes: Thèmes détectés, séparés par des virgules.
        product_id: Référence optionnelle vers un produit.
        date: Date de l'avis (UTC).
    """

    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), index=True)
    text = Column(Text, nullable=False)
    sentiment = Column(String(20), index=True)
    score = Column(Integer)
    confidence = Column(Float, default=0.0)
    keywords = Column(Text, default="")
    themes = Column(Text, default="")
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    date = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    product = relationship("Product", back_populates="reviews")


# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------

def init_db() -> None:
    """Crée toutes les tables dans la base de données si elles n'existent pas."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Fournit une session de base de données pour les endpoints FastAPI.

    Yields:
        Session: Session SQLAlchemy active, automatiquement fermée après usage.

    Note:
        S'utilise comme dépendance FastAPI via ``Depends(get_db)``.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
