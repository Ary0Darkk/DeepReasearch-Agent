from pydantic import BaseModel, Field
from typing import Optional


class SearchResult(BaseModel):
    """Represents a single search result from Tavily"""

    title: str = Field(description="Title of search result")
    url: str = Field(description="URL of the search result")
    content: Optional[str] = Field(description="Content from search")
    score: float = Field(default=0.0, description="Relevance score")


class ResearchQuery(BaseModel):
    """User research query"""

    query: str = Field(description="The research question")
    max_iterations: int = Field(default=3, description="Max research cycles")
    max_sources: int = Field(default=3, description="Sources per iteration")


class Source(BaseModel):
    """A source used in research"""

    url: str
    title: str
    content: str = Field(default="", description="Extracted content")


class ResearchResult(BaseModel):
    """Final research result"""

    answer: str = Field(description="Synthesized answer")
    sources: list[str] = Field(default_factory=list, description="Source URLs")
    iterations_used: int = Field(default=0, description="Research cycles used")
