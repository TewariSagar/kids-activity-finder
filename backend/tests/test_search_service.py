import pytest
from unittest.mock import Mock, patch
from app.services.search_service import TavilySearchService
from app.models.activity import SearchResult


class TestTavilySearchService:
    """Tests for the search service. Uses mocking to avoid real API calls."""

    def test_init_with_provided_key(self):
        """Test that service initializes with provided API key"""
        service = TavilySearchService(api_key="test-key-123")
        assert service.client is not None

    def test_init_with_env_key(self, monkeypatch):
        """Test that service reads API key from environment variable"""
        monkeypatch.setenv("TAVILY_API_KEY", "env-key-456")
        service = TavilySearchService()
        assert service.client is not None

    def test_init_without_key_raises_error(self, monkeypatch):
        """Test that missing API key raises ValueError"""
        monkeypatch.delenv("TAVILY_API_KEY", raising=False)
        with pytest.raises(ValueError, match="Tavily API key not provided"):
            TavilySearchService()

    @patch("app.services.search_service.TavilyClient")
    def test_search_activities_success(self, mock_tavily_client):
        """Test successful search returns structured results"""
        # Setup mock response
        mock_response = {
            "results": [
                {
                    "title": "Summer Camp ABC",
                    "url": "https://example.com/camp1",
                    "content": "Fun summer camp for kids ages 6-12",
                    "source": "example.com"
                },
                {
                    "title": "Basketball League",
                    "url": "https://example.com/league1",
                    "content": "Basketball league for kids",
                    "source": "example.com"
                }
            ]
        }
        mock_tavily_client.return_value.search.return_value = mock_response

        # Create service and search
        service = TavilySearchService(api_key="test-key")
        result = service.search_activities("kids camps near San Francisco")

        # Assert results
        assert result.query == "kids camps near San Francisco"
        assert result.result_count == 2
        assert len(result.results) == 2
        assert result.results[0].title == "Summer Camp ABC"
        assert result.results[1].title == "Basketball League"

    @patch("app.services.search_service.TavilyClient")
    def test_search_activities_empty_results(self, mock_tavily_client):
        """Test search with no results"""
        mock_response = {"results": []}
        mock_tavily_client.return_value.search.return_value = mock_response

        service = TavilySearchService(api_key="test-key")
        result = service.search_activities("obscure activity xyz")

        assert result.result_count == 0
        assert len(result.results) == 0

    @patch("app.services.search_service.TavilyClient")
    def test_search_activities_api_error(self, mock_tavily_client):
        """Test that API errors are caught and re-raised as ValueError"""
        mock_tavily_client.return_value.search.side_effect = Exception("API timeout")

        service = TavilySearchService(api_key="test-key")
        with pytest.raises(ValueError, match="Search failed"):
            service.search_activities("kids camps")

    @patch("app.services.search_service.TavilyClient")
    def test_search_activities_missing_fields(self, mock_tavily_client):
        """Test handling of results with missing fields (uses defaults)"""
        # Some results might be missing fields
        mock_response = {
            "results": [
                {
                    "title": "Camp Name",
                    # missing url, content, source
                }
            ]
        }
        mock_tavily_client.return_value.search.return_value = mock_response

        service = TavilySearchService(api_key="test-key")
        result = service.search_activities("kids camps")

        # Should not crash, use empty strings for missing fields
        assert result.result_count == 1
        assert result.results[0].title == "Camp Name"
        assert result.results[0].url == ""
        assert result.results[0].content == ""

    def test_build_search_query_basic(self):
        """Test basic query building"""
        service = TavilySearchService(api_key="test-key")
        query = service.build_search_query("San Francisco, CA")
        assert "kids activities" in query
        assert "San Francisco, CA" in query

    def test_build_search_query_with_age_and_type(self):
        """Test query building with optional parameters"""
        service = TavilySearchService(api_key="test-key")
        query = service.build_search_query(
            location="San Francisco, CA",
            age_range="ages 5-8",
            activity_type="summer camps"
        )
        assert "kids activities" in query
        assert "summer camps" in query
        assert "ages 5-8" in query
        assert "San Francisco, CA" in query
