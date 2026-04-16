#!/usr/bin/env python3
"""
Interactive CLI chat with AgriChat.

Usage:
    python scripts/chat_cli.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from agri_chatbot.rag.chain import AgriChatChain
from agri_chatbot.tools.calendar import get_current_season

console = Console()

BANNER = """[bold green]
   _____          _  _____ _           _
  |  _  |___ ___|_||     | |_ ___ ___| |_
  |     | . |  _| ||   --|   | .'|  _|  _|
  |__|__|_  |_| |_||_____|_|_|__,|_| |_|
        |___|
[/bold green]
[dim]  Chatbot agricole pour le Burkina Faso[/dim]
[dim]  Tapez 'quit' pour quitter, 'saison' pour le calendrier[/dim]
"""


def main():
    console.print(BANNER)

    try:
        chain = AgriChatChain()
    except Exception as e:
        console.print(f"[red]Erreur d'initialisation: {e}[/red]")
        console.print("Verifiez votre fichier .env (cle Groq ou Ollama)")
        sys.exit(1)

    doc_count = chain.get_knowledge_count()
    if doc_count == 0:
        console.print("[yellow]Base de connaissances vide. Lancez d'abord:[/yellow]")
        console.print("  python scripts/ingest.py")
        console.print("[dim]Le chatbot repondra avec ses connaissances generales.[/dim]\n")
    else:
        console.print(f"[green]Base de connaissances: {doc_count} documents indexes[/green]\n")

    while True:
        try:
            question = console.input("[bold cyan]Vous > [/bold cyan]").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Au revoir![/dim]")
            break

        if not question:
            continue

        if question.lower() in ("quit", "exit", "q"):
            console.print("[dim]Au revoir![/dim]")
            break

        if question.lower() in ("saison", "season"):
            season = get_current_season()
            console.print(Panel(
                f"[bold]{season.name}[/bold]\n"
                f"Moore: {season.name_moore} | Dioula: {season.name_dioula}\n\n"
                f"{season.description}\n\n"
                f"[bold]Activites:[/bold]\n" +
                "\n".join(f"  - {a}" for a in season.activities) +
                f"\n\n[bold]Cultures:[/bold] {', '.join(season.crops)}",
                title="[green]Calendrier agricole[/green]",
                border_style="green",
            ))
            continue

        # Ask the chain
        with console.status("[bold green]Reflexion...[/bold green]"):
            result = chain.ask(question)

        # Display language info if not French
        if result.language.value != "fr":
            console.print(
                f"[dim]Langue detectee: {result.language.value} | "
                f"Requete traduite: {result.translated_query}[/dim]"
            )

        console.print(Panel(
            Markdown(result.answer),
            title="[bold green]AgriChat[/bold green]",
            border_style="green",
        ))

        if result.sources:
            console.print(f"[dim]Sources: {', '.join(result.sources)}[/dim]")

        console.print()


if __name__ == "__main__":
    main()
