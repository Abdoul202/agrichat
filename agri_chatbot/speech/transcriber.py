"""
Speech-to-Text transcription using Whisper.

Two backends:
    - "local": faster-whisper (runs on CPU, good for i5+8GB)
    - "api": Groq Whisper API (faster, needs internet)
"""

from __future__ import annotations

import logging
import tempfile
from dataclasses import dataclass
from pathlib import Path

from agri_chatbot.config import settings

logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    text: str
    language: str
    duration: float = 0.0


class Transcriber:
    """Transcribe audio to text using Whisper."""

    def __init__(self) -> None:
        self.provider = settings.speech.provider.lower()
        self._local_model = None

    def transcribe(self, audio_path: str | Path) -> TranscriptionResult:
        """Transcribe an audio file to text."""
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        if self.provider == "api":
            return self._transcribe_api(audio_path)
        return self._transcribe_local(audio_path)

    def transcribe_bytes(self, audio_bytes: bytes, suffix: str = ".wav") -> TranscriptionResult:
        """Transcribe audio from bytes (for API uploads)."""
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
            f.write(audio_bytes)
            temp_path = Path(f.name)

        try:
            return self.transcribe(temp_path)
        finally:
            temp_path.unlink(missing_ok=True)

    def _transcribe_local(self, audio_path: Path) -> TranscriptionResult:
        """Transcribe using faster-whisper on CPU."""
        if self._local_model is None:
            from faster_whisper import WhisperModel

            self._local_model = WhisperModel(
                settings.speech.whisper_model,
                device="cpu",
                compute_type="int8",
            )

        segments, info = self._local_model.transcribe(
            str(audio_path),
            language=None,  # Auto-detect
            beam_size=5,
        )

        text = " ".join(segment.text for segment in segments).strip()
        logger.info(
            "Transcribed (local): lang=%s, duration=%.1fs, text=%s...",
            info.language, info.duration, text[:60],
        )

        return TranscriptionResult(
            text=text,
            language=info.language or "fr",
            duration=info.duration,
        )

    def _transcribe_api(self, audio_path: Path) -> TranscriptionResult:
        """Transcribe using Groq Whisper API."""
        import httpx

        url = "https://api.groq.com/openai/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {settings.llm.groq_api_key}"}

        with open(audio_path, "rb") as f:
            files = {"file": (audio_path.name, f, "audio/wav")}
            data = {
                "model": "whisper-large-v3",
                "response_format": "verbose_json",
            }

            response = httpx.post(
                url, headers=headers, files=files, data=data, timeout=30.0
            )
            response.raise_for_status()

        result = response.json()
        text = result.get("text", "").strip()
        language = result.get("language", "fr")
        duration = result.get("duration", 0.0)

        logger.info(
            "Transcribed (API): lang=%s, duration=%.1fs, text=%s...",
            language, duration, text[:60],
        )

        return TranscriptionResult(text=text, language=language, duration=duration)
