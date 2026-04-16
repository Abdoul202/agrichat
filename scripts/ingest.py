#!/usr/bin/env python3
"""
Ingest documents into the knowledge base.

Usage:
    python scripts/ingest.py                    # Ingest all docs in data/documents/
    python scripts/ingest.py path/to/file.pdf   # Ingest a single file
    python scripts/ingest.py --clear            # Clear store then re-ingest
"""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.table import Table

from agri_chatbot.config import settings
from agri_chatbot.rag.loader import DocumentLoader
from agri_chatbot.rag.store import AgriKnowledgeStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
console = Console()


def main():
    store = AgriKnowledgeStore()
    loader = DocumentLoader()

    if "--clear" in sys.argv:
        console.print("[yellow]Clearing knowledge base...[/yellow]")
        store.clear()
        sys.argv.remove("--clear")

    # Determine source
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
        if target.is_file():
            docs = loader.load_file(target)
        elif target.is_dir():
            docs = loader.load_directory(target)
        else:
            console.print(f"[red]Not found: {target}[/red]")
            sys.exit(1)
    else:
        docs_dir = settings.documents_dir
        console.print(f"Loading from: {docs_dir}")
        docs = loader.load_directory(docs_dir)

    if not docs:
        console.print("[yellow]No documents found to ingest.[/yellow]")
        console.print(f"Place PDF/DOCX/TXT files in: {settings.documents_dir}")
        sys.exit(0)

    # Ingest
    with console.status("[bold blue]Embedding documents...[/bold blue]"):
        count = store.add_documents(docs)

    # Summary
    table = Table(title="Ingestion Complete")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Chunks processed", str(count))
    table.add_row("Total in store", str(store.count()))
    console.print(table)


if __name__ == "__main__":
    main()
