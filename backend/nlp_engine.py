"""
Module IA — Analyse de sentiment, extraction de mots-clés, détection de thèmes.

Pipeline NLP complet utilisant :
  - Transformers (nlptown/bert-base-multilingual-uncased-sentiment)
    pour le scoring de sentiment (1-5 étoiles).
  - spaCy (fr_core_news_sm) pour l'extraction linguistique
    (groupes nominaux, adjectifs, correspondance thématique).
"""

import logging
from collections import Counter

import spacy
from transformers import pipeline as transformers_pipeline

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Chargement des modèles au démarrage
# ---------------------------------------------------------------------------

logger.info("Chargement du modèle Transformers d'analyse de sentiment...")
try:
    sentiment_analyzer = transformers_pipeline(
        "sentiment-analysis",
        model="nlptown/bert-base-multilingual-uncased-sentiment",
    )
    logger.info("Modèle Transformers chargé avec succès.")
except Exception as e:
    logger.error("Erreur Transformers : %s", e)
    sentiment_analyzer = None

logger.info("Chargement du modèle spaCy (fr_core_news_sm)...")
try:
    nlp = spacy.load("fr_core_news_sm")
    logger.info("Modèle spaCy chargé avec succès.")
except Exception as e:
    logger.error("Erreur spaCy : %s", e)
    nlp = None


# ---------------------------------------------------------------------------
# Thèmes prédéfinis pour une agence de marketing digital
# ---------------------------------------------------------------------------

THEME_KEYWORDS: dict[str, list[str]] = {
    "Service Client": [
        "service", "support", "assistance", "aide", "réponse",
        "réactivité", "réactif", "écoute", "accueil",
    ],
    "Qualité Produit": [
        "produit", "qualité", "fiable", "solide", "défaut",
        "cassé", "abîmé", "fonctionnel", "performance",
    ],
    "Prix & Tarifs": [
        "prix", "tarif", "cher", "coût", "abordable",
        "rapport", "budget", "facture", "paiement",
    ],
    "Livraison": [
        "livraison", "délai", "rapide", "lent", "colis",
        "emballage", "expédition", "retard", "arrivé",
    ],
    "Interface & UX": [
        "site", "interface", "application", "navigation", "intuitif",
        "design", "ergonomie", "lent", "bug",
    ],
    "Communication": [
        "communication", "email", "message", "notification",
        "informé", "suivi", "campagne", "marketing",
    ],
    "Résultats & ROI": [
        "résultat", "vente", "augmenté", "performance", "trafic",
        "conversion", "retour", "investissement", "croissance",
    ],
    "Créativité": [
        "créatif", "créativité", "idée", "original",
        "innovant", "contenu", "visuel", "design",
    ],
}


# ---------------------------------------------------------------------------
# Fonctions d'extraction
# ---------------------------------------------------------------------------

def extract_keywords(text: str) -> list[str]:
    """Extrait les groupes nominaux et adjectifs pertinents d'un texte.

    Utilise spaCy pour identifier les noun chunks et les adjectifs isolés,
    puis dédoublonne le résultat en conservant l'ordre d'apparition.

    Args:
        text: Texte brut à analyser.

    Returns:
        Liste de mots-clés (max 8), en minuscules et dédoublonnés.
    """
    if not nlp or not text:
        return []

    doc = nlp(text)
    keywords: list[str] = []

    # Groupes nominaux (sans déterminants, ponctuation ni prépositions)
    for chunk in doc.noun_chunks:
        if chunk.root.pos_ == "PRON":
            continue
        clean = " ".join(
            tok.text for tok in chunk if tok.pos_ not in ("DET", "PUNCT", "ADP")
        ).strip()
        if len(clean) > 2:
            keywords.append(clean.lower())

    # Adjectifs isolés (non déjà présents dans un groupe nominal)
    for tok in doc:
        if tok.pos_ == "ADJ" and len(tok.text) > 3 and tok.text.lower() not in keywords:
            keywords.append(tok.text.lower())

    # Dédoublonner en gardant l'ordre d'apparition
    seen: set[str] = set()
    unique: list[str] = []
    for kw in keywords:
        if kw not in seen:
            seen.add(kw)
            unique.append(kw)

    return unique[:8]


def detect_themes(text: str) -> list[str]:
    """Détecte les thèmes récurrents dans un texte via correspondance lexicale.

    Compare le texte (en minuscules) aux mots-clés de chaque thème prédéfini.
    Un thème est retenu dès qu'au moins un de ses mots-clés est trouvé.

    Args:
        text: Texte brut à analyser.

    Returns:
        Liste des noms de thèmes détectés.
    """
    if not text:
        return []

    text_lower = text.lower()
    return [
        theme
        for theme, words in THEME_KEYWORDS.items()
        if any(w in text_lower for w in words)
    ]


# ---------------------------------------------------------------------------
# Analyse complète d'un avis
# ---------------------------------------------------------------------------

def analyze_sentiment(text: str) -> dict:
    """Analyse complète d'un avis client.

    Combine le scoring de sentiment (Transformers), l'extraction de mots-clés
    (spaCy) et la détection de thèmes (correspondance lexicale).

    Args:
        text: Texte de l'avis à analyser.

    Returns:
        Dictionnaire contenant :
            - sentiment (str): "Positif", "Négatif" ou "Neutre"
            - score (int): Intensité de 1 à 5
            - confidence (float): Confiance du modèle (0.0 à 1.0)
            - keywords (str): Mots-clés séparés par des virgules
            - themes (str): Thèmes séparés par des virgules
    """
    result = {
        "sentiment": "Neutre",
        "score": 3,
        "confidence": 0.0,
        "keywords": "",
        "themes": "",
    }

    if not text or not text.strip():
        return result

    # --- Sentiment via Transformers ---
    if sentiment_analyzer:
        try:
            # Tronque à 512 tokens (limite du modèle BERT)
            res = sentiment_analyzer(text[:512])[0]
            score_val = int(res["label"].split()[0])  # "4 stars" -> 4
            confidence = round(res["score"], 3)

            result["score"] = score_val
            result["confidence"] = confidence

            if score_val >= 4:
                result["sentiment"] = "Positif"
            elif score_val <= 2:
                result["sentiment"] = "Négatif"
            else:
                result["sentiment"] = "Neutre"
        except Exception as e:
            logger.error("Erreur lors de l'analyse Transformers : %s", e)

    # --- Mots-clés via spaCy ---
    result["keywords"] = ", ".join(extract_keywords(text))

    # --- Thèmes via correspondance lexicale ---
    result["themes"] = ", ".join(detect_themes(text))

    return result


# ---------------------------------------------------------------------------
# Agrégation pour les rapports
# ---------------------------------------------------------------------------

def aggregate_themes(reviews_data: list[dict]) -> dict:
    """Agrège les thèmes sur un ensemble d'avis et retourne un comptage ordonné.

    Args:
        reviews_data: Liste de dicts contenant au minimum une clé "themes"
                      (chaîne de thèmes séparés par des virgules).

    Returns:
        Dictionnaire {nom_du_thème: nombre_d'occurrences}, trié par fréquence
        décroissante, limité aux 10 premiers thèmes.
    """
    counter: Counter[str] = Counter()

    for review in reviews_data:
        themes_str = review.get("themes", "")
        if themes_str:
            for theme in themes_str.split(", "):
                theme = theme.strip()
                if theme:
                    counter[theme] += 1

    return dict(counter.most_common(10))


def extract_strengths_weaknesses(reviews_data: list[dict]) -> dict:
    """Sépare les mots-clés des avis positifs (points forts) et négatifs (améliorations).

    Args:
        reviews_data: Liste de dicts contenant "sentiment" et "keywords".

    Returns:
        Dictionnaire avec deux sous-clés :
            - points_forts: {mot-clé: nombre_de_mentions} (top 8)
            - points_amelioration: {mot-clé: nombre_de_mentions} (top 8)
    """
    strengths: Counter[str] = Counter()
    weaknesses: Counter[str] = Counter()

    for review in reviews_data:
        kws = [k.strip() for k in review.get("keywords", "").split(",") if k.strip()]
        if review.get("sentiment") == "Positif":
            strengths.update(kws)
        elif review.get("sentiment") == "Négatif":
            weaknesses.update(kws)

    return {
        "points_forts": dict(strengths.most_common(8)),
        "points_amelioration": dict(weaknesses.most_common(8)),
    }
