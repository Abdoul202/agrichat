"""
Language detection and translation support.

Supports: French (fr), Moore (mos), Dioula (dyu)
Uses the LLM itself for lightweight detection and translation,
since dedicated Moore/Dioula NLP models are scarce.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from langchain_core.language_models import BaseChatModel


class Language(str, Enum):
    FRENCH = "fr"
    MOORE = "mos"
    DIOULA = "dyu"
    UNKNOWN = "unknown"


# Common phrases for basic detection before hitting the LLM
LANGUAGE_MARKERS = {
    Language.MOORE: [
        "n ye", "yaa", "wakat", "roog", "biiga", "barka", "laafi",
        "kibare", "wend", "naam", "ti m", "fo", "mam", "ned",
        "kom", "sida", "beoog", "runda", "zaka", "pug",
    ],
    Language.DIOULA: [
        "aw ni", "baara", "dugu", "sene", "ji", "malo", "tiga",
        "kene", "san", "tile", "sugu", "a ye", "ka", "bana",
        "furaw", "i ni ce", "i ni sogoma", "ala ka",
    ],
}

DETECT_PROMPT = """Detect the language of this text. The text is from a farmer in Burkina Faso.
Possible languages: French (fr), Moore (mos), Dioula (dyu).

Text: "{text}"

Respond with ONLY the language code: fr, mos, or dyu"""

TRANSLATE_PROMPT = """You are a translator specializing in West African languages.
Translate the following {source_lang} text to {target_lang}.
Keep agricultural terminology accurate. If unsure about a term, keep it in the original language.

Text: "{text}"

Translation:"""


@dataclass
class DetectionResult:
    language: Language
    confidence: str  # "high" from markers, "medium" from LLM


def detect_language(text: str, llm: BaseChatModel | None = None) -> DetectionResult:
    """Detect language using markers first, then LLM fallback."""
    text_lower = text.lower().strip()

    # Rule-based detection
    for lang, markers in LANGUAGE_MARKERS.items():
        matches = sum(1 for m in markers if m in text_lower)
        if matches >= 2:
            return DetectionResult(language=lang, confidence="high")

    # Check for obvious French
    french_markers = ["je", "les", "des", "pour", "comment", "est", "une", "mon", "mes"]
    french_matches = sum(1 for m in french_markers if f" {m} " in f" {text_lower} ")
    if french_matches >= 2:
        return DetectionResult(language=Language.FRENCH, confidence="high")

    # LLM fallback
    if llm:
        try:
            response = llm.invoke(DETECT_PROMPT.format(text=text))
            code = response.content.strip().lower()
            lang_map = {"fr": Language.FRENCH, "mos": Language.MOORE, "dyu": Language.DIOULA}
            if code in lang_map:
                return DetectionResult(language=lang_map[code], confidence="medium")
        except Exception:
            pass

    return DetectionResult(language=Language.FRENCH, confidence="medium")


def translate_to_french(text: str, source_lang: Language, llm: BaseChatModel) -> str:
    """Translate Moore or Dioula text to French for RAG retrieval."""
    if source_lang == Language.FRENCH:
        return text

    lang_names = {Language.MOORE: "Moore", Language.DIOULA: "Dioula"}
    prompt = TRANSLATE_PROMPT.format(
        source_lang=lang_names.get(source_lang, "Moore"),
        target_lang="French",
        text=text,
    )

    response = llm.invoke(prompt)
    return response.content.strip()


def translate_from_french(text: str, target_lang: Language, llm: BaseChatModel) -> str:
    """Translate French response back to user's language."""
    if target_lang == Language.FRENCH:
        return text

    lang_names = {Language.MOORE: "Moore", Language.DIOULA: "Dioula"}
    prompt = TRANSLATE_PROMPT.format(
        source_lang="French",
        target_lang=lang_names.get(target_lang, "Moore"),
        text=text,
    )

    response = llm.invoke(prompt)
    return response.content.strip()
