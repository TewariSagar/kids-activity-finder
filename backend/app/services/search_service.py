import os
import logging
from typing import Optional
from tavily import TavilyClient
from app.models.activity import SearchResult, ActivitySearchResults

logger = logging.getLogger(__name__)


class TavilySearchService:
    """
    Service for searching kids activities using Tavily API.
    Handles API communication, error handling, and response formatting.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Tavily search service.

        Args:
            api_key: Tavily API key. If not provided, reads from TAVILY_API_KEY env var.

        Raises:
            ValueError: If no API key is provided or found in environment.
        """
        key = api_key or os.getenv("TAVILY_API_KEY")
        if not key:
            raise ValueError(
                "Tavily API key not provided. Set TAVILY_API_KEY environment variable."
            )
        self.client = TavilyClient(api_key=key)

    def search_activities(
        self,
        query: str,
        search_depth: str = "basic",
        max_results: int = 25
    ) -> ActivitySearchResults:
        """
        Search for kids activities using Tavily API.

        Args:
            query: Search query (e.g., "kids camps near San Francisco")
            search_depth: "basic" for quick search, "advanced" for deeper search
            max_results: Maximum number of results to return

        Returns:
            ActivitySearchResults containing structured search results

        Raises:
            ValueError: If search fails or API returns error
        """
        try:
            # Call Tavily API
            response = self.client.search(
                query=query,
                search_depth=search_depth,
                max_results=max_results,
                include_images=False,  # We only need text for activity info
                include_answer=False,  # We'll use Claude to parse, not Tavily's answer
            )

            # Extract and structure results from Tavily response
            results = [
                SearchResult(
                    title=result.get("title", ""),
                    url=result.get("url", ""),
                    content=result.get("content", ""),
                    source=result.get("source", ""),
                )
                for result in response.get("results", [])
            ]

            return ActivitySearchResults(
                query=query,
                results=results,
                result_count=len(results)
            )

        except Exception as e:
            logger.error(f"Tavily search failed for query '{query}': {str(e)}")
            raise ValueError(f"Search failed: {str(e)}")

    def build_search_query(
        self,
        location: str,
        age_range: Optional[str] = None,
        activity_type: Optional[str] = None
    ) -> str:
        """
        Build a search query for kids activities.

        Args:
            location: Location description (e.g., "near San Francisco, CA")
            age_range: Optional age range (e.g., "ages 5-8")
            activity_type: Optional activity type (e.g., "summer camps")

        Returns:
            Formatted search query string
        """
        # Comprehensive search for all types of structured kids activities
        # Includes camps, classes, programs, and workshops
        query_parts = [
            "summer camps OR summer classes OR VBS OR vacation bible school",
            "OR sports camps OR dance camps OR music lessons OR art classes",
            "OR coding camps OR STEM programs OR workshops",
            "OR kids classes OR youth programs OR summer programs",
            "OR ballet classes OR piano lessons OR art workshops",
            "OR library programs OR community classes",
            location
        ]

        if activity_type:
            query_parts.append(activity_type)

        if age_range:
            query_parts.append(age_range)

        return " ".join(query_parts)
