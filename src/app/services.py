"""Registre des services métier futurs."""

from dataclasses import dataclass
from typing import Any


@dataclass
class AppServices:
    """Conteneur injecté dans l'interface via ServicesContext.

    Les champs sont volontairement vides pour la phase 2. Ils recevront
    ensuite les services réels sans modifier les signatures des pages.
    """

    workout: Any | None = None
    history: Any | None = None
    statistics: Any | None = None
    exercises: Any | None = None
    programs: Any | None = None
