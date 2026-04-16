"""
RAG Chain - The core Q&A pipeline.

Flow:
    1. Detect user language (fr / mos / dyu)
    2. If not French, translate query to French for retrieval
    3. Retrieve relevant documents from ChromaDB
    4. Generate answer using LLM with retrieved context
    5. If user spoke Moore/Dioula, translate answer back
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from agri_chatbot.core.language import (
    Language,
    detect_language,
    translate_from_french,
    translate_to_french,
)
from agri_chatbot.core.llm import get_llm
from agri_chatbot.rag.store import AgriKnowledgeStore

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Tu es AgriChat, un assistant agricole expert pour les agriculteurs du Burkina Faso et du Sahel.

Regles:
- Reponds de maniere claire, pratique et adaptee aux realites du Sahel
- Donne des conseils concrets avec des quantites, periodes et methodes precises
- Si tu n'es pas sur d'une information, dis-le clairement
- Privilegise les techniques accessibles (faible cout, materiaux locaux)
- Mentionne les risques importants (maladies, ravageurs, secheresse)
- Adapte tes reponses au calendrier agricole sahelien (saison des pluies juin-octobre)

Contexte documentaire:
{context}

Si le contexte ne contient pas d'information pertinente, reponds avec tes connaissances generales
mais signale que tu n'as pas trouve de reference specifique dans la documentation."""

QA_PROMPT = """{system}

Question de l'agriculteur: {question}

Reponse:"""


@dataclass
class ChatResponse:
    answer: str
    language: Language
    sources: list[str] = field(default_factory=list)
    translated_query: str = ""
    original_answer_fr: str = ""


class AgriChatChain:
    """RAG-powered agricultural Q&A chain."""

    def __init__(self) -> None:
        self.store = AgriKnowledgeStore()
        self.llm = get_llm()

    def ask(self, question: str, n_docs: int = 5) -> ChatResponse:
        """Process a question through the full RAG pipeline."""
        # 1. Detect language
        detection = detect_language(question, self.llm)
        user_lang = detection.language
        logger.info("Detected language: %s (%s)", user_lang.value, detection.confidence)

        # 2. Translate to French if needed
        query_fr = question
        if user_lang != Language.FRENCH:
            query_fr = translate_to_french(question, user_lang, self.llm)
            logger.info("Translated query: %s", query_fr)

        # 3. Retrieve relevant documents
        results = self.store.search(query_fr, n_results=n_docs)

        context_parts = []
        sources = []
        for r in results:
            # Only include results with reasonable similarity
            if r["distance"] is not None and r["distance"] < 1.5:
                context_parts.append(r["content"])
                if r["filename"] and r["filename"] not in sources:
                    sources.append(r["filename"])

        context = "\n\n---\n\n".join(context_parts) if context_parts else "Aucun document pertinent trouve."

        # 4. Generate answer
        system = SYSTEM_PROMPT.format(context=context)
        prompt = QA_PROMPT.format(system=system, question=query_fr)

        response = self.llm.invoke(prompt)
        answer_fr = response.content.strip()

        # 5. Translate back if needed
        if user_lang != Language.FRENCH:
            answer = translate_from_french(answer_fr, user_lang, self.llm)
        else:
            answer = answer_fr

        return ChatResponse(
            answer=answer,
            language=user_lang,
            sources=sources,
            translated_query=query_fr if user_lang != Language.FRENCH else "",
            original_answer_fr=answer_fr if user_lang != Language.FRENCH else "",
        )

    def get_knowledge_count(self) -> int:
        return self.store.count()
