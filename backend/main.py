"""
Backend API — FastAPI

Expose les endpoints couvrant les 3 modules du cahier des charges :
  Module 1 : Collecte (ajout manuel, import CSV, gestion des produits/services)
  Module 2 : Analyse (sentiment, mots-clés, thèmes)
  Module 3 : Rapport (stats, évolution temporelle, points forts/faibles, thèmes)

La configuration (CORS, BDD) est chargée depuis le fichier .env
via le module config.
"""

import csv
import io
import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from .config import settings
from .database import engine, get_db, init_db, Review, Product
from .nlp_engine import (
    analyze_sentiment,
    aggregate_themes,
    extract_strengths_weaknesses,
)

# ---------------------------------------------------------------------------
# Configuration du logging au niveau applicatif
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------
init_db()

app = FastAPI(
    title="VoxAI – API d'Analyse de Sentiment",
    description="Agent IA d'analyse de sentiment des avis clients",
    version="2.0.0",
)

# --- CORS sécurisé : origines chargées depuis .env ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

logger.info(
    "CORS configuré pour les origines : %s (env=%s)",
    settings.cors_origin_list,
    settings.app_env,
)


# ========================================================================
# Pydantic Schemas
# ========================================================================

class ProductCreate(BaseModel):
    """Schéma de création d'un produit/service."""

    name: str
    description: str = ""


class ProductResponse(BaseModel):
    """Schéma de réponse pour un produit/service."""

    id: int
    name: str
    description: str
    created_at: datetime

    class Config:
        from_attributes = True


class ReviewCreate(BaseModel):
    """Schéma de création d'un avis client."""

    source: str
    text: str
    product_id: Optional[int] = None
    date: Optional[datetime] = None


class ReviewResponse(BaseModel):
    """Schéma de réponse pour un avis analysé."""

    id: int
    source: str
    text: str
    sentiment: str
    score: int
    confidence: float
    keywords: str
    themes: str
    product_id: Optional[int]
    date: datetime

    class Config:
        from_attributes = True


# ========================================================================
# Module 1 — Collecte : Produits
# ========================================================================

@app.get("/")
def root():
    """Point de contrôle de santé de l'API."""
    return {"message": "VoxAI – API d'analyse de sentiment v2"}


@app.post("/products/", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Crée un nouveau produit/service.

    Args:
        product: Données du produit à créer.
        db: Session de base de données (injectée).

    Returns:
        Le produit créé avec son identifiant et sa date de création.

    Raises:
        HTTPException 400: Si un produit portant le même nom existe déjà.
    """
    existing = db.query(Product).filter(Product.name == product.name).first()
    if existing:
        raise HTTPException(400, "Ce produit/service existe déjà.")

    db_product = Product(name=product.name, description=product.description)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.get("/products/", response_model=list[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    """Liste tous les produits/services, triés par nom alphabétique.

    Args:
        db: Session de base de données (injectée).

    Returns:
        Liste de tous les produits enregistrés.
    """
    return db.query(Product).order_by(Product.name).all()


# ========================================================================
# Module 1 — Collecte : Avis (ajout unitaire + import)
# ========================================================================

@app.post("/reviews/", response_model=ReviewResponse)
def create_review(review: ReviewCreate, db: Session = Depends(get_db)):
    """Ajoute un avis, l'analyse automatiquement via le pipeline NLP et l'enregistre.

    Args:
        review: Données de l'avis (source, texte, produit optionnel, date optionnelle).
        db: Session de base de données (injectée).

    Returns:
        L'avis analysé et enregistré, avec sentiment, score, mots-clés et thèmes.
    """
    analysis = analyze_sentiment(review.text)
    db_review = Review(
        source=review.source,
        text=review.text,
        sentiment=analysis["sentiment"],
        score=analysis["score"],
        confidence=analysis["confidence"],
        keywords=analysis["keywords"],
        themes=analysis["themes"],
        product_id=review.product_id,
        date=review.date or datetime.now(timezone.utc),
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review


@app.post("/import/")
def import_reviews(reviews: list[ReviewCreate], db: Session = Depends(get_db)):
    """Importe un lot d'avis en JSON, les analyse et les enregistre en une transaction.

    Args:
        reviews: Liste d'avis au format ReviewCreate.
        db: Session de base de données (injectée).

    Returns:
        Message de confirmation avec le nombre d'avis importés.
    """
    count = 0
    for r in reviews:
        analysis = analyze_sentiment(r.text)
        db.add(Review(
            source=r.source,
            text=r.text,
            sentiment=analysis["sentiment"],
            score=analysis["score"],
            confidence=analysis["confidence"],
            keywords=analysis["keywords"],
            themes=analysis["themes"],
            product_id=r.product_id,
            date=r.date or datetime.now(timezone.utc),
        ))
        count += 1

    db.commit()
    return {"message": f"{count} avis importés et analysés."}


@app.post("/import-csv/")
async def import_csv(
    file: UploadFile = File(...),
    source: str = Form("CSV"),
    product_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
):
    """Importe des avis depuis un fichier CSV, les analyse et les enregistre.

    Le CSV doit contenir au minimum une colonne ``text``.
    Colonnes optionnelles : ``source``, ``date``, ``product_id``.

    Args:
        file: Fichier CSV uploadé.
        source: Source par défaut si absente du CSV.
        product_id: Produit par défaut si absent du CSV.
        db: Session de base de données (injectée).

    Returns:
        Message de confirmation avec le nombre d'avis importés.
    """
    content = await file.read()
    decoded = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(decoded))

    count = 0
    for row in reader:
        text = row.get("text", "").strip()
        if not text:
            continue

        row_source = row.get("source", source).strip() or source
        row_pid = row.get("product_id")
        pid = int(row_pid) if row_pid and row_pid.strip() else product_id

        analysis = analyze_sentiment(text)
        db.add(Review(
            source=row_source,
            text=text,
            sentiment=analysis["sentiment"],
            score=analysis["score"],
            confidence=analysis["confidence"],
            keywords=analysis["keywords"],
            themes=analysis["themes"],
            product_id=pid,
            date=datetime.now(timezone.utc),
        ))
        count += 1

    db.commit()
    return {"message": f"{count} avis importés depuis CSV."}


# ========================================================================
# Module 2 — Consultation des avis analysés
# ========================================================================

@app.get("/reviews/", response_model=list[ReviewResponse])
def get_reviews(
    skip: int = 0,
    limit: int = 100,
    product_id: Optional[int] = None,
    sentiment: Optional[str] = None,
    source: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Récupère les avis avec filtres optionnels et pagination.

    Args:
        skip: Nombre d'avis à ignorer (pagination).
        limit: Nombre maximum d'avis à retourner.
        product_id: Filtre par identifiant de produit.
        sentiment: Filtre par sentiment (Positif, Négatif, Neutre).
        source: Filtre par source (Google, WhatsApp, Email, etc.).
        db: Session de base de données (injectée).

    Returns:
        Liste des avis filtrés, triés par date décroissante.
    """
    query = db.query(Review)

    if product_id:
        query = query.filter(Review.product_id == product_id)
    if sentiment:
        query = query.filter(Review.sentiment == sentiment)
    if source:
        query = query.filter(Review.source == source)

    return query.order_by(Review.date.desc()).offset(skip).limit(limit).all()


# ========================================================================
# Module 3 — Rapport : Statistiques globales
# ========================================================================

@app.get("/stats/")
def get_stats(product_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Retourne les statistiques globales : total, score moyen, répartitions.

    Args:
        product_id: Filtre optionnel par identifiant de produit.
        db: Session de base de données (injectée).

    Returns:
        Dictionnaire avec total, average_score, sentiments et sources.
    """
    query = db.query(Review)
    if product_id:
        query = query.filter(Review.product_id == product_id)

    total = query.count()
    if total == 0:
        return {"total": 0, "average_score": 0, "sentiments": {}, "sources": {}}

    # Répartition par sentiment
    sentiments = dict(
        query.with_entities(Review.sentiment, func.count(Review.id))
        .group_by(Review.sentiment)
        .all()
    )
    # Répartition par source
    sources = dict(
        query.with_entities(Review.source, func.count(Review.id))
        .group_by(Review.source)
        .all()
    )
    # Score moyen
    avg = query.with_entities(func.avg(Review.score)).scalar()

    return {
        "total": total,
        "average_score": round(avg, 2) if avg else 0,
        "sentiments": sentiments,
        "sources": sources,
    }


# ========================================================================
# Module 3 — Rapport : Évolution du sentiment dans le temps
# ========================================================================

@app.get("/stats/timeline/")
def get_timeline(product_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Retourne le score moyen et le nombre d'avis agrégés par jour.

    Args:
        product_id: Filtre optionnel par identifiant de produit.
        db: Session de base de données (injectée).

    Returns:
        Liste de dictionnaires {day, avg_score, count} triés chronologiquement.
    """
    day_col = func.date(Review.date).label("day")
    query = db.query(
        day_col,
        func.avg(Review.score).label("avg_score"),
        func.count(Review.id).label("count"),
    )

    if product_id:
        query = query.filter(Review.product_id == product_id)

    rows = query.group_by(day_col).order_by(day_col).all()
    return [
        {"day": r.day, "avg_score": round(r.avg_score, 2), "count": r.count}
        for r in rows
    ]


# ========================================================================
# Module 3 — Rapport : Thèmes récurrents + Points forts / Améliorations
# ========================================================================

@app.get("/stats/report/")
def get_report(product_id: Optional[int] = None, db: Session = Depends(get_db)):
    """Génère un rapport synthétique complet.

    Combine la répartition des thèmes récurrents avec l'extraction
    des points forts (avis positifs) et points d'amélioration (avis négatifs).

    Args:
        product_id: Filtre optionnel par identifiant de produit.
        db: Session de base de données (injectée).

    Returns:
        Dictionnaire avec themes, points_forts et points_amelioration.
    """
    query = db.query(Review)
    if product_id:
        query = query.filter(Review.product_id == product_id)

    reviews_raw = query.all()
    if not reviews_raw:
        return {"themes": {}, "points_forts": {}, "points_amelioration": {}}

    data = [
        {
            "sentiment": r.sentiment,
            "keywords": r.keywords or "",
            "themes": r.themes or "",
        }
        for r in reviews_raw
    ]

    themes = aggregate_themes(data)
    sw = extract_strengths_weaknesses(data)

    return {
        "themes": themes,
        "points_forts": sw["points_forts"],
        "points_amelioration": sw["points_amelioration"],
    }
