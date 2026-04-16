"""Tests for agricultural calendar."""

from datetime import date

from agri_chatbot.tools.calendar import get_current_season, get_season_advice


def test_rainy_season_july():
    season = get_current_season(date(2026, 7, 15))
    assert "Semis" in season.name or "pluies" in season.name


def test_dry_season_january():
    season = get_current_season(date(2026, 1, 10))
    assert "seche" in season.name.lower() or "Contre-saison" in season.name


def test_harvest_season_october():
    season = get_current_season(date(2026, 10, 20))
    assert "Recolte" in season.name or "pluies" in season.name.lower()


def test_season_has_activities():
    season = get_current_season(date(2026, 6, 1))
    assert len(season.activities) > 0
    assert len(season.crops) > 0


def test_season_has_local_names():
    season = get_current_season(date(2026, 8, 1))
    assert season.name_moore != ""
    assert season.name_dioula != ""


def test_season_advice_returns_string():
    advice = get_season_advice(date(2026, 4, 1))
    assert "Saison actuelle" in advice
    assert "Activites recommandees" in advice
