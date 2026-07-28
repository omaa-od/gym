"""Registre des services métier futurs."""

from dataclasses import dataclass
from typing import Any


@dataclass
class AppServices:
    """Conteneur injecté dans l'interface via ServicesContext.

    Les champs sont volontairement vides pendant la phase 2.
    """

    workout: Any | None = None
    history: Any | None = None
    statistics: Any | None = None
    exercises: Any | None = None
    programs: Any | None = None