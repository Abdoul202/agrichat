# AgriChat BF

**Chatbot agricole multilingue pour le Burkina Faso**

Assistant IA conversationnel qui repond aux questions des agriculteurs du Sahel en **Francais**, **Moore** et **Dioula**. Utilise un systeme RAG (Retrieval-Augmented Generation) alimente par des documents agronomiques locaux, avec support de l'input vocal.

> Concu pour les realites du Sahel : faible connectivite, langues locales, techniques agricoles accessibles.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    FastAPI Server                    │
│    POST /chat    POST /chat/voice    POST /ingest   │
├──────────┬──────────────┬───────────────────────────┤
│          │              │                           │
│  Whisper STT    Language Detection     RAG Chain    │
│  (voice→text)   (fr/mos/dyu)    (retrieve+generate)│
│          │              │              │            │
│          └──────┬───────┘      ┌───────┤            │
│                 │              │       │            │
│          Translation      ChromaDB   LLM           │
│         (Moore↔French)   (embeddings) (Groq/Ollama)│
│          (Dioula↔French)      │                    │
│                          Document Loader            │
│                        (PDF, DOCX, TXT)             │
├─────────────────────────────────────────────────────┤
│  Crop Database (7 cultures) | Sahelian Calendar     │
└─────────────────────────────────────────────────────┘
```

## Features

| Feature | Description |
|---------|-------------|
| **RAG Pipeline** | Ingestion de documents agronomiques → embeddings multilingues → retrieval semantique → generation contextuelle |
| **3 langues** | Francais, Moore, Dioula avec detection automatique et traduction bidirectionnelle |
| **Input vocal** | Transcription via Whisper (API Groq ou local CPU) pour les agriculteurs peu lettrés |
| **Base de cultures** | 7 cultures du Sahel (mil, sorgho, mais, niebe, arachide, oignon, tomate) avec noms en 3 langues, maladies, ravageurs, conseils |
| **Calendrier sahelien** | 5 saisons agricoles avec activites et cultures recommandees par periode |
| **API REST** | FastAPI avec endpoints texte, voix, ingestion et stats |
| **CLI interactive** | Chat en terminal avec Rich |
| **Documents inclus** | 2 guides de demo (mil/sorgho, maraichage contre-saison) |

## Tech Stack

- **Python 3.10+**
- **LangChain** - Orchestration RAG + LLM
- **ChromaDB** - Vector store avec embeddings multilingues (paraphrase-multilingual-MiniLM)
- **Groq API** - LLM (Llama 3.3 70B) + Whisper STT - gratuit et rapide
- **FastAPI** - API REST
- **faster-whisper** - Transcription locale CPU (alternative a l'API)
- **Rich** - Interface CLI
- **sentence-transformers** - Embeddings multilingues

## Quick Start

### Prerequisites

- Python 3.10+
- Cle API Groq gratuite : [console.groq.com](https://console.groq.com)

### Setup

```bash
git clone https://github.com/Abdoul202/agri-chatbot.git
cd agri-chatbot

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Editer .env avec votre cle Groq
```

### Ingestion des documents

```bash
# Indexer les guides de demo inclus
python scripts/ingest.py

# Ou indexer un fichier specifique
python scripts/ingest.py path/to/guide_agricole.pdf

# Reinitialiser et re-indexer
python scripts/ingest.py --clear
```

### Chat en terminal

```bash
python scripts/chat_cli.py
```

```
Vous > Comment cultiver le mil au Sahel?
AgriChat > Le mil (Pennisetum glaucum) est la cereale la plus adaptee...

Vous > N ye ki bʋʋd wakat la?
AgriChat > [Detecte: Moore] Ki bʋʋdã segd n maan saaga wakate...

Vous > saison
[Affiche le calendrier agricole actuel]
```

### API REST

```bash
uvicorn agri_chatbot.api.app:app --reload

# Endpoints:
# POST /chat          {"question": "Comment semer le mil?"}
# POST /chat/voice    (upload audio file)
# POST /ingest        (upload PDF/DOCX/TXT)
# GET  /health
# GET  /stats
```

### Tests

```bash
pytest tests/ -v
```

## API Reference

### POST /chat
```json
// Request
{"question": "Quand semer l'arachide?", "n_docs": 5}

// Response
{
  "answer": "L'arachide se seme en juin-juillet...",
  "language": "fr",
  "sources": ["guide_mil_sorgho_sahel.txt"],
  "translated_query": "",
  "original_answer_fr": ""
}
```

### POST /chat/voice
```bash
curl -X POST http://localhost:8000/chat/voice \
  -F "audio=@question.wav"
```

### POST /ingest
```bash
curl -X POST http://localhost:8000/ingest \
  -F "file=@guide_agricole.pdf"
```

## Project Structure

```
agri-chatbot/
├── agri_chatbot/
│   ├── api/
│   │   └── app.py              # FastAPI endpoints
│   ├── core/
│   │   ├── llm.py              # LLM provider (Groq/Ollama)
│   │   └── language.py         # Detection + traduction (fr/mos/dyu)
│   ├── rag/
│   │   ├── chain.py            # RAG Q&A pipeline
│   │   ├── store.py            # ChromaDB vector store
│   │   └── loader.py           # Document loader (PDF/DOCX/TXT)
│   ├── speech/
│   │   └── transcriber.py      # Whisper STT (API + local)
│   └── tools/
│       ├── calendar.py         # Calendrier agricole sahelien
│       └── crop_db.py          # Base de donnees des cultures
├── scripts/
│   ├── ingest.py               # CLI ingestion de documents
│   └── chat_cli.py             # Chat interactif terminal
├── data/
│   ├── documents/              # Guides agronomiques (2 inclus)
│   └── embeddings/             # ChromaDB persistence
├── tests/
│   ├── test_language.py
│   ├── test_crop_db.py
│   ├── test_calendar.py
│   ├── test_loader.py
│   └── test_api.py
├── requirements.txt
└── .env.example
```

## Crop Database

| Culture | Francais | Moore | Dioula | Cycle |
|---------|----------|-------|--------|-------|
| Mil | Mil (petit mil) | Ki | Saniyo | 75-120j |
| Sorgho | Sorgho | Ka | Kende | 90-150j |
| Mais | Mais | Kamaana | Kabato | 80-120j |
| Niebe | Niebe (haricot) | Benga | Soso | 60-90j |
| Arachide | Arachide | Seng-kaama | Tiga | 90-120j |
| Oignon | Oignon | Gaabga | Jaburu | 120-150j |
| Tomate | Tomate | Tomaate | Tamatisi | 90-120j |

## Roadmap

- [x] **v0.1** - RAG pipeline, 3 langues, API, CLI, calendrier, base cultures
- [ ] **v0.2** - Interface Streamlit, historique de conversation
- [ ] **v0.3** - Diagnostic par image (photo de plante malade → identification)
- [ ] **v0.4** - Integration SMS (Africa's Talking) pour zones sans internet
- [ ] **v1.0** - App mobile Flutter, mode hors-ligne

## Author

**OUEDRAOGO Abdoulaye** - [GitHub](https://github.com/Abdoul202)

## License

MIT
