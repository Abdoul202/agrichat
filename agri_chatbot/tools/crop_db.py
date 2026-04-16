"""
Crop Database - Reference data for major Sahelian crops.

Provides structured information about crops commonly grown
in Burkina Faso for quick lookup by the chatbot.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CropInfo:
    name_fr: str
    name_moore: str
    name_dioula: str
    scientific_name: str
    cycle_days: tuple[int, int]
    planting_months: tuple[int, ...]
    water_needs_mm: tuple[int, int]
    soil_types: list[str]
    spacing_cm: str
    seed_rate_kg_ha: float
    common_diseases: list[str]
    common_pests: list[str]
    tips: list[str]


CROPS: dict[str, CropInfo] = {
    "mil": CropInfo(
        name_fr="Mil (petit mil)",
        name_moore="Ki",
        name_dioula="Saniyo",
        scientific_name="Pennisetum glaucum",
        cycle_days=(75, 120),
        planting_months=(6, 7),
        water_needs_mm=(300, 500),
        soil_types=["Sableux", "Sablo-limoneux", "Pauvre en nutriments (tolerant)"],
        spacing_cm="80x80 en poquet, 3-5 graines/poquet",
        seed_rate_kg_ha=5.0,
        common_diseases=["Mildiou", "Charbon", "Ergot"],
        common_pests=["Foreur de tige", "Mineuse de l'epi", "Oiseaux granivores"],
        tips=[
            "Semer apres 2 bonnes pluies (sol humide sur 10cm)",
            "Demarier a 2-3 plants/poquet 15 jours apres levee",
            "Apport d'uree 30 jours apres semis (50kg/ha)",
            "Varietes recommandees au BF: IKMP5, ZATIB, HKP",
        ],
    ),
    "sorgho": CropInfo(
        name_fr="Sorgho",
        name_moore="Ka",
        name_dioula="Kende",
        scientific_name="Sorghum bicolor",
        cycle_days=(90, 150),
        planting_months=(6, 7),
        water_needs_mm=(400, 600),
        soil_types=["Argilo-sableux", "Limoneux", "Sols lourds (tolerant)"],
        spacing_cm="80x40 en poquet, 3-5 graines/poquet",
        seed_rate_kg_ha=8.0,
        common_diseases=["Charbon", "Anthracnose", "Moisissures du grain"],
        common_pests=["Cecidomyie", "Punaise des panicules", "Striga"],
        tips=[
            "Bon predecesseur: niebe ou arachide (fixation azote)",
            "Fumure organique 3-5 tonnes/ha avant labour",
            "Varietes photo-sensibles pour zones sud",
            "Recolter quand les grains sont durs (test ongle)",
        ],
    ),
    "mais": CropInfo(
        name_fr="Mais",
        name_moore="Kamaana",
        name_dioula="Kabato",
        scientific_name="Zea mays",
        cycle_days=(80, 120),
        planting_months=(6, 7),
        water_needs_mm=(500, 800),
        soil_types=["Limoneux", "Argilo-limoneux", "Sols fertiles et profonds"],
        spacing_cm="80x40, 1-2 graines/poquet",
        seed_rate_kg_ha=20.0,
        common_diseases=["Striure", "Helminthosporiose", "Pourriture de l'epi"],
        common_pests=["Chenille legionnaire", "Foreur de tige", "Charancor du grain"],
        tips=[
            "Exigeant en eau - eviter les zones trop seches",
            "NPK (100kg/ha) au semis + uree (50kg/ha) a 30 jours",
            "Varietes recommandees: Bondofa, SR21, Espoir",
            "Stocker en epi avec spathes pour meilleure conservation",
        ],
    ),
    "niebe": CropInfo(
        name_fr="Niebe (haricot)",
        name_moore="Benga",
        name_dioula="Soso",
        scientific_name="Vigna unguiculata",
        cycle_days=(60, 90),
        planting_months=(7, 8),
        water_needs_mm=(300, 500),
        soil_types=["Sableux", "Sablo-limoneux", "Sols pauvres (fixe azote)"],
        spacing_cm="75x25 en poquet, 2 graines",
        seed_rate_kg_ha=15.0,
        common_diseases=["Cercosporiose", "Bacteriose", "Virus de la mosaique"],
        common_pests=["Bruche (stockage)", "Thrips", "Punaise"],
        tips=[
            "Excellent en association avec mil ou sorgho",
            "Fixe l'azote - ameliore le sol pour la culture suivante",
            "Recolter les gousses seches rapidement (eviter eclatement)",
            "Stocker avec cendres ou piment pile contre les bruches",
        ],
    ),
    "arachide": CropInfo(
        name_fr="Arachide",
        name_moore="Seng-kaama",
        name_dioula="Tiga",
        scientific_name="Arachis hypogaea",
        cycle_days=(90, 120),
        planting_months=(6, 7),
        water_needs_mm=(400, 600),
        soil_types=["Sableux", "Sablo-limoneux", "Sols legers et bien draines"],
        spacing_cm="40x15, 1-2 graines decorticuees",
        seed_rate_kg_ha=40.0,
        common_diseases=["Cercosporiose", "Rouille", "Aflatoxine (stockage)"],
        common_pests=["Iule", "Termites", "Pucerons"],
        tips=[
            "Decortiquer 1-2 jours avant semis maximum",
            "Ne pas enterrer trop profond (3cm max)",
            "Apport de phosphate au semis favorise la fructification",
            "Secher rapidement apres arrachage (prevenir aflatoxine)",
        ],
    ),
    "oignon": CropInfo(
        name_fr="Oignon",
        name_moore="Gaabga",
        name_dioula="Jaburu",
        scientific_name="Allium cepa",
        cycle_days=(120, 150),
        planting_months=(10, 11),
        water_needs_mm=(350, 550),
        soil_types=["Limoneux", "Argilo-limoneux", "Sols riches et bien draines"],
        spacing_cm="20x10 en planches, repiquage a 4-6 feuilles",
        seed_rate_kg_ha=5.0,
        common_diseases=["Mildiou", "Pourriture du bulbe", "Alternariose"],
        common_pests=["Thrips", "Mouche de l'oignon"],
        tips=[
            "Pepiniere 45-60 jours avant repiquage",
            "Arroser regulierement mais arreter 15 jours avant recolte",
            "Variete Violet de Galmi tres appreciee au Sahel",
            "Stocker en claies sureleves a l'ombre avec ventilation",
        ],
    ),
    "tomate": CropInfo(
        name_fr="Tomate",
        name_moore="Tomaate",
        name_dioula="Tamatisi",
        scientific_name="Solanum lycopersicum",
        cycle_days=(90, 120),
        planting_months=(10, 11, 2, 3),
        water_needs_mm=(400, 600),
        soil_types=["Limoneux", "Argilo-limoneux", "Sols riches en matiere organique"],
        spacing_cm="80x40, tuteurage recommande",
        seed_rate_kg_ha=0.3,
        common_diseases=["Fletrissement bacterien", "Alternariose", "Virus TYLCV"],
        common_pests=["Noctuelle", "Aleurode (mouche blanche)", "Acariens"],
        tips=[
            "Pepiniere sous ombriere 25-30 jours",
            "Rotation obligatoire (eviter sol ayant porte solanacees)",
            "Paillage pour maintenir humidite et reduire maladies",
            "Varietes tolerantes a la chaleur: Mongal, Tropimech",
        ],
    ),
}


def get_crop_info(crop_name: str) -> CropInfo | None:
    """Look up crop by French, Moore, or Dioula name."""
    name_lower = crop_name.lower().strip()

    # Direct key match
    if name_lower in CROPS:
        return CROPS[name_lower]

    # Search by all name fields
    for crop in CROPS.values():
        names = [
            crop.name_fr.lower(),
            crop.name_moore.lower(),
            crop.name_dioula.lower(),
        ]
        if any(name_lower in n or n in name_lower for n in names):
            return crop

    return None


def list_crops() -> list[dict]:
    """Return summary of all crops."""
    return [
        {
            "key": key,
            "name_fr": c.name_fr,
            "name_moore": c.name_moore,
            "name_dioula": c.name_dioula,
            "cycle": f"{c.cycle_days[0]}-{c.cycle_days[1]} jours",
        }
        for key, c in CROPS.items()
    ]
