"""Tests for crop database."""

from agri_chatbot.tools.crop_db import get_crop_info, list_crops


def test_get_mil_by_french_name():
    crop = get_crop_info("mil")
    assert crop is not None
    assert crop.name_fr == "Mil (petit mil)"
    assert crop.scientific_name == "Pennisetum glaucum"


def test_get_mil_by_moore_name():
    crop = get_crop_info("Ki")
    assert crop is not None
    assert crop.name_moore == "Ki"


def test_get_arachide_by_dioula_name():
    crop = get_crop_info("Tiga")
    assert crop is not None
    assert crop.name_dioula == "Tiga"


def test_unknown_crop_returns_none():
    assert get_crop_info("banane plantain") is None


def test_list_crops_not_empty():
    crops = list_crops()
    assert len(crops) >= 7
    names = [c["key"] for c in crops]
    assert "mil" in names
    assert "sorgho" in names
    assert "oignon" in names


def test_crop_has_all_fields():
    crop = get_crop_info("sorgho")
    assert crop is not None
    assert crop.cycle_days[0] < crop.cycle_days[1]
    assert len(crop.common_diseases) > 0
    assert len(crop.tips) > 0
