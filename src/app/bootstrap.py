"""
Initialisation globale de l'application.

Ce module est appelé une seule fois au démarrage.
Il prépare tout ce qui est nécessaire avant l'affichage
des premières pages Flet.

Il ne contient aucune logique métier.
Il orchestre uniquement les différents systèmes.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.data.paths import ensure_directories, DATABASE_PATH
from src.data.database import initialize_database

# Ces imports seront activés lorsque les repositories existeront
# from data.repositories.settings_repository import SettingsRepository
# from data.repositories.workout_repository import WorkoutRepository


@dataclass
class BootstrapResult:
    """
    Résultat du démarrage.

    Les informations retournées ici pourront ensuite être injectées
    dans AppState.
    """

    database_path: str

    preferences: dict

    interrupted_workout: dict | None



def bootstrap() -> BootstrapResult:
    """
    Lance toutes les opérations nécessaires au démarrage.

    Ordre volontaire :

    1. Préparer les dossiers persistants.
    2. Initialiser SQLite.
    3. Appliquer migrations + seed.
    4. Charger les préférences.
    5. Chercher une séance interrompue.

    Retourne un état initial exploitable par l'application.
    """

    # ---------------------------------------------------------
    # 1) Préparation stockage persistant
    # ---------------------------------------------------------

    ensure_directories()


    # ---------------------------------------------------------
    # 2-4) Base de données
    #
    # initialize_database() doit :
    #
    # - créer workouts.db si absent
    # - appliquer les migrations nécessaires
    # - importer les seeds si première installation
    #
    # ---------------------------------------------------------

    initialize_database()
    print ("done")


    # ---------------------------------------------------------
    # 5) Chargement préférences utilisateur
    # ---------------------------------------------------------

    preferences = load_preferences()



    # ---------------------------------------------------------
    # 6) Recherche séance interrompue
    # ---------------------------------------------------------

    interrupted_workout = detect_interrupted_workout()



    return BootstrapResult(
        database_path=str(DATABASE_PATH),
        preferences=preferences,
        interrupted_workout=interrupted_workout,
    )



# =============================================================
# Fonctions temporaires
# =============================================================
#
# Elles existent maintenant comme points d'extension.
# Elles seront remplacées par des repositories.
# =============================================================


def load_preferences() -> dict:
    """
    Charge les paramètres utilisateur.

    Exemple futur :

    {
        "theme": "dark",
        "default_rest": 90,
        "sound_enabled": True
    }

    """

    return {}



def detect_interrupted_workout() -> dict | None:
    """
    Recherche une séance commencée mais non terminée.

    Exemple :

    workout.status = "active"

    Retour :

    {
        "id": 15,
        "started_at": 1785570229,
        "exercise": "Bench Press"
    }

    """

    return None