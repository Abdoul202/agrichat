"""Tests for language detection."""

from agri_chatbot.core.language import Language, detect_language


def test_detect_french():
    result = detect_language("Comment je peux cultiver les tomates dans mon champ?")
    assert result.language == Language.FRENCH


def test_detect_moore_markers():
    result = detect_language("Mam dat n ye barka wakat kibare laafi")
    assert result.language == Language.MOORE
    assert result.confidence == "high"


def test_detect_dioula_markers():
    result = detect_language("Aw ni ce, baara ka sene ji malo")
    assert result.language == Language.DIOULA
    assert result.confidence == "high"


def test_short_text_defaults_to_french():
    result = detect_language("bonjour")
    # Short text without strong markers may default
    assert result.language in (Language.FRENCH, Language.UNKNOWN)
