"""
FastAPI application - REST API for the agricultural chatbot.

Endpoints:
    POST /chat          Text-based question
    POST /chat/voice    Voice-based question (audio upload)
    POST /ingest        Upload documents to knowledge base
    GET  /health        Health check
    GET  /stats         Knowledge base statistics
"""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agri_chatbot.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AgriChat BF",
    description="Chatbot agricole multilingue pour le Burkina Faso",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy-loaded singletons
_chain = None
_transcriber = None


def _get_chain():
    global _chain
    if _chain is None:
        from agri_chatbot.rag.chain import AgriChatChain
        _chain = AgriChatChain()
    return _chain


def _get_transcriber():
    global _transcriber
    if _transcriber is None:
        from agri_chatbot.speech.transcriber import Transcriber
        _transcriber = Transcriber()
    return _transcriber


# --- Request / Response Models ---

class ChatRequest(BaseModel):
    question: str
    n_docs: int = 5


class ChatResponse(BaseModel):
    answer: str
    language: str
    sources: list[str]
    translated_query: str = ""
    original_answer_fr: str = ""


class VoiceChatResponse(ChatResponse):
    transcription: str
    audio_language: str
    audio_duration: float = 0.0


class IngestResponse(BaseModel):
    filename: str
    chunks_added: int


class StatsResponse(BaseModel):
    documents_count: int
    status: str


# --- Endpoints ---

@app.get("/health")
async def health():
    return {"status": "ok", "service": "AgriChat BF", "version": "0.1.0"}


@app.get("/stats", response_model=StatsResponse)
async def stats():
    chain = _get_chain()
    count = chain.get_knowledge_count()
    return StatsResponse(
        documents_count=count,
        status="ready" if count > 0 else "empty - ingest documents first",
    )


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Ask a question in French, Moore, or Dioula."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    chain = _get_chain()
    result = chain.ask(request.question, n_docs=request.n_docs)

    return ChatResponse(
        answer=result.answer,
        language=result.language.value,
        sources=result.sources,
        translated_query=result.translated_query,
        original_answer_fr=result.original_answer_fr,
    )


@app.post("/chat/voice", response_model=VoiceChatResponse)
async def chat_voice(audio: UploadFile = File(...)):
    """Ask a question via voice recording."""
    if not audio.content_type or not audio.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="File must be an audio file")

    content = await audio.read()
    if len(content) > 25 * 1024 * 1024:  # 25MB limit
        raise HTTPException(status_code=413, detail="Audio file too large (max 25MB)")

    suffix = Path(audio.filename).suffix if audio.filename else ".wav"

    # Transcribe
    transcriber = _get_transcriber()
    transcription = transcriber.transcribe_bytes(content, suffix=suffix)

    if not transcription.text.strip():
        raise HTTPException(status_code=422, detail="Could not transcribe audio")

    # Chat
    chain = _get_chain()
    result = chain.ask(transcription.text)

    return VoiceChatResponse(
        answer=result.answer,
        language=result.language.value,
        sources=result.sources,
        translated_query=result.translated_query,
        original_answer_fr=result.original_answer_fr,
        transcription=transcription.text,
        audio_language=transcription.language,
        audio_duration=transcription.duration,
    )


@app.post("/ingest", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)):
    """Upload a document to the knowledge base."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename required")

    allowed_ext = {".pdf", ".docx", ".txt", ".md"}
    ext = Path(file.filename).suffix.lower()
    if ext not in allowed_ext:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_ext)}",
        )

    # Save uploaded file
    docs_dir = Path(settings.documents_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    filepath = docs_dir / file.filename

    content = await file.read()
    filepath.write_bytes(content)

    # Load and index
    from agri_chatbot.rag.loader import DocumentLoader
    from agri_chatbot.rag.store import AgriKnowledgeStore

    loader = DocumentLoader()
    chunks = loader.load_file(filepath)

    store = AgriKnowledgeStore()
    count = store.add_documents(chunks)

    return IngestResponse(filename=file.filename, chunks_added=count)
