import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from src.chains import research_flow
from src.observability.tracer import configure_langfuse
from src.stats.collector import StatsCollector


console = Console()


def print_welcome():
    welcome_msg = """
# DeepResearch Agent

Research agent: Type your queries below
"""
    console.print(Panel(welcome_msg, border_style="blue"))


def main():
    configure_langfuse()
    stats = StatsCollector()

    print_welcome()

    while True:
        query = Prompt.ask("[bold cyan]Research Query[/bold cyan]", default=None)

        if not query or query.lower() in ["exit", "quit", "q"]:
            console.print("[yellow]Goodbye![/yellow]")
            break

        console.print(f"[dim]Researching: {query}[/dim]")

        result = asyncio.run(research_flow.run_research(query))

        console.print(
            Panel(result.answer, title="Research Answer", border_style="green")
        )

        console.print(f"[dim]Sources ({len(result.sources)}):[/dim]")
        for url in result.sources[:5]:
            console.print(f"  • {url}")

        if len(result.sources) > 5:
            console.print(f"  ... and {len(result.sources) - 5} more")

        stats.increment_research_completed()

    stats.print_summary()


if __name__ == "__main__":
    main()
