"""
Sahelian Agricultural Calendar - Season and crop timing reference.

Provides context-aware advice based on the current date
and the Sahelian agricultural cycle.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class SeasonInfo:
    name: str
    name_moore: str
    name_dioula: str
    description: str
    activities: list[str]
    crops: list[str]


SEASONS: list[dict] = [
    {
        "months": (3, 4, 5),
        "info": SeasonInfo(
            name="Saison seche chaude",
            name_moore="Sek wakate",
            name_dioula="Tile waati",
            description="Periode la plus chaude. Preparation des sols et des semences.",
            activities=[
                "Preparation et labour des champs",
                "Achat et tri des semences",
                "Reparation du materiel agricole",
                "Application de fumure organique",
                "Amenagement des diguettes anti-erosives",
            ],
            crops=["Preparation mil", "Preparation sorgho", "Preparation mais"],
        ),
    },
    {
        "months": (6, 7),
        "info": SeasonInfo(
            name="Debut saison des pluies - Semis",
            name_moore="Saaga wakate sɩngrɩ",
            name_dioula="Sanji waati daminɛ",
            description="Premieres pluies. Periode cruciale de semis.",
            activities=[
                "Semis du mil et du sorgho (apres 2-3 bonnes pluies)",
                "Semis du mais",
                "Semis du niebe (haricot)",
                "Premier sarclage 15 jours apres levee",
                "Traitement des semences contre les insectes",
            ],
            crops=["Mil", "Sorgho", "Mais", "Niebe", "Arachide"],
        ),
    },
    {
        "months": (8, 9),
        "info": SeasonInfo(
            name="Pleine saison des pluies - Entretien",
            name_moore="Saaga wakate sʋka",
            name_dioula="Sanji waati cɛma",
            description="Pluies regulieres. Entretien intensif des cultures.",
            activities=[
                "Sarclage regulier (2eme et 3eme sarclage)",
                "Application d'engrais NPK et uree",
                "Buttage du mil et du sorgho",
                "Surveillance des ravageurs (chenilles, criquets)",
                "Repiquage du riz (zones irriguees)",
                "Semis du sesame et du voandzou",
            ],
            crops=["Mil", "Sorgho", "Riz", "Mais", "Niebe", "Sesame", "Voandzou"],
        ),
    },
    {
        "months": (10, 11),
        "info": SeasonInfo(
            name="Fin des pluies - Recoltes",
            name_moore="Saaga wakate baasgr",
            name_dioula="Sanji waati laban",
            description="Fin des pluies. Periode de maturation et recolte.",
            activities=[
                "Recolte du mil et du sorgho",
                "Recolte du mais et du niebe",
                "Recolte de l'arachide",
                "Sechage et stockage des recoltes",
                "Traitement des greniers (protection insectes)",
                "Cultures maraicheres de contre-saison",
            ],
            crops=["Recolte cereales", "Tomate", "Oignon", "Chou", "Laitue"],
        ),
    },
    {
        "months": (12, 1, 2),
        "info": SeasonInfo(
            name="Saison seche froide - Contre-saison",
            name_moore="Waood wakate",
            name_dioula="Nɛnɛ waati",
            description="Saison fraiche. Maraichage de contre-saison.",
            activities=[
                "Cultures maraicheres irriguees",
                "Vente et commercialisation des recoltes",
                "Compostage et preparation fumure",
                "Entretien des puits et forages",
                "Formation et echanges entre producteurs",
            ],
            crops=["Tomate", "Oignon", "Pomme de terre", "Chou", "Carotte", "Haricot vert"],
        ),
    },
]


def get_current_season(today: date | None = None) -> SeasonInfo:
    """Get the current agricultural season based on date."""
    if today is None:
        today = date.today()

    month = today.month
    for season in SEASONS:
        if month in season["months"]:
            return season["info"]

    # Fallback
    return SEASONS[0]["info"]


def get_season_advice(today: date | None = None) -> str:
    """Generate season-specific advice string."""
    season = get_current_season(today)

    advice = f"Saison actuelle: {season.name}\n"
    advice += f"{season.description}\n\n"
    advice += "Activites recommandees:\n"
    for activity in season.activities:
        advice += f"  - {activity}\n"
    advice += f"\nCultures en cours: {', '.join(season.crops)}"

    return advice
