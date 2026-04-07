import dspy

from src.agents.planner import PlannerAgent
from src.agents.research import ResearchAgent
from src.tools.tavily import search_web
from src.tools.fetcher import fetch_and_extract
from src.schemas.models import Source, ResearchResult
from src.config import get_settings
from src.llm import LLM_REGISTRY
from src.stats.collector import StatsCollector

_settings = get_settings()
_default_lm = LLM_REGISTRY[_settings.default_model]
dspy.configure(lm=_default_lm)


class ResearchFlow:
    """Orchestrates the research process"""

    def __init__(self, lm=None):
        self.lm = lm or _default_lm
        self.planner = PlannerAgent(lm=self.lm)
        self.research_agent = ResearchAgent(lm=self.lm)
        self.settings = _settings
        self.stats = StatsCollector()

    async def research(self, question: str) -> ResearchResult:
        """Execute research flow"""
        current_findings = ""
        search_history = []
        all_sources = []
        iteration = 0
        answer = ""

        while iteration < self.settings.max_iterations:
            iteration += 1

            plan = self.planner(
                question=question,
                current_findings=current_findings,
                history=search_history,
            )

            if plan["next_action"] == "finish" and (all_sources or current_findings):
                break

            queries = [q.strip() for q in plan["next_queries"].split(",") if q.strip()]
            search_history.extend(queries)

            for query in queries[: self.settings.max_sources_per_iteration]:
                results = search_web(query, max_results=5)

                for result in results[: self.settings.max_sources_per_iteration]:
                    content = await fetch_and_extract(
                        result.url, max_length=self.settings.max_content_length
                    )
                    if content:
                        source = Source(
                            url=result.url, title=result.title, content=content
                        )
                        all_sources.append(source)

            context = "\n\n".join(
                f"Source: {s.title}\nURL: {s.url}\nContent: {s.content[:1000]}"
                for s in all_sources
            )

            answer = self.research_agent(question, context)
            current_findings = f"{answer}\n\nSources:\n" + "\n".join(
                f"- {s.url}" for s in all_sources
            )

        if not answer and all_sources:
            context = "\n\n".join(
                f"Source: {s.title}\nURL: {s.url}\nContent: {s.content[:1000]}"
                for s in all_sources
            )
            answer = self.research_agent(question, context)

        if not answer:
            if not all_sources:
                answer = "I couldn't find any sources for that query. Try a different question."
            else:
                answer = "I found sources but couldn't generate a proper answer. Try rephrasing your question."

        return ResearchResult(
            answer=answer,
            sources=[s.url for s in all_sources],
            iterations_used=iteration,
        )


async def run_research(question: str, lm=None) -> ResearchResult:
    """Run research flow"""
    flow = ResearchFlow(lm=lm)
    result = await flow.research(question)
    return result
