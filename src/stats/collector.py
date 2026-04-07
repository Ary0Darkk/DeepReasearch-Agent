from dataclasses import dataclass
from typing import Dict, Any
from datetime import datetime


@dataclass
class APICallStats:
    """Statistics for a single API call"""

    model: str
    latency_ms: float
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost: float = 0.0
    success: bool = True
    error: str = ""

    # Token pricing (approximate, per 1M tokens)
    PRICING = {}

    def calculate_cost(self) -> float:
        """Calculate estimated cost based on token usage"""
        pricing = self.PRICING.get(self.model, {"input": 0.0, "output": 0.0})

        input_cost = (self.input_tokens / 1_000_000) * pricing["input"]
        output_cost = (self.output_tokens / 1_000_000) * pricing["output"]

        return input_cost + output_cost


class StatsCollector:
    """Collector and aggregates API call statistics"""

    def __init__(self):
        self.calls: list[APICallStats] = []
        self.tool_calls: Dict[str, int] = {
            "tavily_search": 0,
            "url_fetch": 0,
        }
        self.research_completed: int = 0
        self.start_time = datetime.now()

    def add_call(self, stats: APICallStats):
        """Add a single API call statistics"""
        self.calls.append(stats)

    def add_tool_call(self, tool_name: str):
        """Increment tool call counter"""
        if tool_name in self.tool_calls:
            self.tool_calls[tool_name] += 1

    def increment_research_completed(self):
        """Increment completed research counter"""
        self.research_completed += 1

    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics"""
        total_calls = len(self.calls)
        successful_calls = sum(1 for c in self.calls if c.success)
        failed_calls = total_calls - successful_calls

        total_latency = sum(c.latency_ms for c in self.calls)
        avg_latency = total_latency / total_calls if total_calls > 0 else 0

        total_input_tokens = sum(c.input_tokens for c in self.calls)

        total_output_tokens = sum(c.output_tokens for c in self.calls)

        total_cost = sum(c.calculate_cost() for c in self.calls)

        return {
            "total_research_tasks": self.research_completed,
            "total_llm_calls": total_calls,
            "successful_calls": successful_calls,
            "failed_calls": failed_calls,
            "total_latency_ms": round(total_latency, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "total_estimated_cost": round(total_cost, 4),
            "total_calls": self.tool_calls,
        }

    def print_summary(self):
        """Print formatted summary to console"""

        from rich.console import Console
        from rich.table import Table

        console = Console()
        summary = self.get_summary()

        table = Table(title="API statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Research Tasks", str(summary["total_research_tasks"]))
        table.add_row("LLM Calls", str(summary["successful_calls"]))
        table.add_row("Failed", str(summary["failed_calls"]))
        table.add_row("Avg Latency", f"{summary['avg_latency_ms']}ms")
        table.add_row("Input Tokens", str(summary["total_input_tokens"]))
        table.add_row("Output Tokens", str(summary["total_output_tokens"]))
        table.add_row("Est. Cost", f"${summary['total_estimated_cost']}")

        console.print(table)

        # Tool calls
        tool_table = Table(title="Total Calls")
        tool_table.add_column("Tool", style="cyan")
        tool_table.add_column("Count", style="yellow")

        for tool, count in summary["tool_calls"].items():
            tool_table.add_row(tool, str(count))

        console.print(tool_table)
