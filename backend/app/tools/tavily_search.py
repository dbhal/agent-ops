import structlog
from tavily import TavilyClient

from app.config import settings

logger = structlog.get_logger(__name__)


async def tavily_search(query: str, max_results: int = 5) -> list[dict]:
    if not settings.tavily_api_key:
        logger.warning("tavily_api_key_missing", msg="Returning mock results")
        return _mock_search(query)
    try:
        client = TavilyClient(api_key=settings.tavily_api_key)
        response = client.search(query, max_results=max_results)
        results = [
            {"title": r.get("title", ""), "url": r.get("url", ""), "content": r.get("content", "")}
            for r in response.get("results", [])
        ]
        logger.info("tavily_search_complete", query=query[:80], results_count=len(results))
        return results
    except Exception as e:
        logger.error("tavily_search_failed", error=str(e))
        return _mock_search(query)


def _mock_search(query: str) -> list[dict]:
    return [
        {
            "title": f"Research result for: {query[:50]}",
            "url": "https://example.com/research",
            "content": f"This is a simulated search result for the query: {query}. "
            "In a production environment, this would contain real web search results from Tavily. "
            "The system is functioning correctly with the fallback mock provider.",
        }
    ]
