"""
Module de configuration centralisée de l'application VoxAI.

Charge les variables d'environnement depuis le fichier `.env` situé
à la racine du dossier backend, avec des valeurs par défaut sûres.
Utilise pydantic-settings pour la validation de types.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Paramètres globaux de l'application, chargés depuis le fichier .env.

    Attributes:
        database_url: URL de connexion à la base de données.
        cors_origins: Liste des origines autorisées pour les requêtes CORS.
        app_env: Environnement d'exécution (development, staging, production).
    """

    database_url: str = "sqlite:///./reviews.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    app_env: str = "development"

    @property
    def cors_origin_list(self) -> list[str]:
        """Convertit la chaîne CORS_ORIGINS en liste exploitable par FastAPI."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        """Indique si l'application tourne en mode production."""
        return self.app_env == "production"

    model_config = {
        "env_file": Path(__file__).resolve().parent / ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# Instance unique importée par les autres modules
settings = Settings()
