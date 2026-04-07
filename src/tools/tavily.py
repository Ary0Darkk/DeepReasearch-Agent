from tavily import TavilyClient
import os

from src.config import get_settings
from src.schemas.models import SearchResult


def get_client() -> TavilyClient:
    """Get or create Tavily Client"""
    settings = get_settings()
    api_key = settings.tavily_api_key or os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not set")
    return TavilyClient(api_key=api_key)


def search_web(
    query: str,
    max_results: int = 5,
    include_answer: bool = False,
    include_images: bool = False,
):
    """Tavily call for web search"""
    client = get_client()
    response = client.search(
        query,
        max_results=max_results,
        include_answer=include_answer,
        include_images=include_images,
        search_depth="advanced",
    )
    results = []
    for item in response.get("results", []):
        results.append(
            SearchResult(
                title=item.get("title", ""),
                url=item.get("url", ""),
                content=item.get("content", ""),
                score=item.get("score", 0.0),
            )
        )

    return results
