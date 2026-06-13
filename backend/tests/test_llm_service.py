import pytest
import json
from unittest.mock import Mock, patch
from app.services.llm_service import LLMParsingService
from app.models.activity import SearchResult, Activity


class TestLLMParsingService:
    """Tests for the LLM parsing service. Uses mocking for Anthropic API."""

    def test_init_with_provided_key(self):
        """Test that service initializes with provided API key"""
        service = LLMParsingService(api_key="test-key-123")
        assert service.client is not None
        assert service.model == "claude-haiku-4-5-20251001"

    def test_init_with_env_key(self, monkeypatch):
        """Test that service reads API key from environment variable"""
        monkeypatch.setenv("ANTHROPIC_API_KEY", "env-key-456")
        service = LLMParsingService()
        assert service.client is not None

    def test_init_without_key_raises_error(self, monkeypatch):
        """Test that missing API key raises ValueError"""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        with pytest.raises(ValueError, match="Anthropic API key not provided"):
            LLMParsingService()

    @patch("app.services.llm_service.Anthropic")
    def test_parse_activities_success(self, mock_anthropic):
        """Test successful parsing of activities from search results"""
        # Mock Claude's response
        mock_response = {
            "activities": [
                {
                    "name": "Summer Camp ABC",
                    "date": "June 15-20, 2024",
                    "age_range": "ages 6-12",
                    "cost": "$500",
                    "description": "Fun summer camp with sports and arts",
                    "link": "https://example.com/camp1"
                },
                {
                    "name": "Basketball League",
                    "date": "Saturdays year-round",
                    "age_range": "ages 8-14",
                    "cost": "$100 per session",
                    "description": "Competitive basketball league",
                    "link": "https://example.com/league1"
                }
            ],
            "parsing_notes": None
        }

        mock_client = Mock()
        mock_message = Mock()
        mock_message.content = [Mock(text=json.dumps(mock_response))]
        mock_client.messages.create.return_value = mock_message
        mock_anthropic.return_value = mock_client

        # Create service and parse
        service = LLMParsingService(api_key="test-key")
        search_results = [
            SearchResult(
                title="Summer Camp ABC",
                url="https://example.com/camp1",
                content="Fun summer camp with sports and arts for kids ages 6-12. June 15-20, 2024. Cost: $500",
                source="example.com"
            )
        ]

        result = service.parse_activities(search_results, location="San Francisco, CA")

        # Assert
        assert len(result.activities) == 2
        assert result.activities[0].name == "Summer Camp ABC"
        assert result.activities[0].age_range == "ages 6-12"
        assert result.activities[1].name == "Basketball League"

    @patch("app.services.llm_service.Anthropic")
    def test_parse_activities_with_markdown_json(self, mock_anthropic):
        """Test parsing when Claude wraps JSON in markdown code blocks"""
        response_with_markdown = """
Here are the activities I found:

```json
{
  "activities": [
    {
      "name": "Art Class",
      "date": "Mondays & Wednesdays",
      "age_range": "ages 4-8",
      "cost": "Free",
      "description": "Kids art class",
      "link": "https://example.com/art"
    }
  ],
  "parsing_notes": null
}
```
"""

        mock_client = Mock()
        mock_message = Mock()
        mock_message.content = [Mock(text=response_with_markdown)]
        mock_client.messages.create.return_value = mock_message
        mock_anthropic.return_value = mock_client

        service = LLMParsingService(api_key="test-key")
        search_results = [
            SearchResult(
                title="Art Class",
                url="https://example.com/art",
                content="Free art class for kids",
                source="example.com"
            )
        ]

        result = service.parse_activities(search_results)

        # Should successfully parse despite markdown wrapping
        assert len(result.activities) == 1
        assert result.activities[0].name == "Art Class"
        assert result.activities[0].cost == "Free"

    @patch("app.services.llm_service.Anthropic")
    def test_parse_activities_invalid_json(self, mock_anthropic):
        """Test that invalid JSON response raises ValueError"""
        mock_client = Mock()
        mock_message = Mock()
        mock_message.content = [Mock(text="This is not JSON")]
        mock_client.messages.create.return_value = mock_message
        mock_anthropic.return_value = mock_client

        service = LLMParsingService(api_key="test-key")
        search_results = [
            SearchResult(
                title="Test",
                url="https://example.com",
                content="Test content",
                source="example.com"
            )
        ]

        with pytest.raises(ValueError, match="invalid JSON"):
            service.parse_activities(search_results)

    def test_format_results_for_prompt(self):
        """Test that search results are formatted correctly for prompt"""
        service = LLMParsingService(api_key="test-key")
        search_results = [
            SearchResult(
                title="Camp 1",
                url="https://example.com/1",
                content="Content 1",
                source="example.com"
            ),
            SearchResult(
                title="Camp 2",
                url="https://example.com/2",
                content="Content 2",
                source="example.com"
            )
        ]

        formatted = service._format_results_for_prompt(search_results)

        assert "Result 1:" in formatted
        assert "Result 2:" in formatted
        assert "Title: Camp 1" in formatted
        assert "Camp 2" in formatted
        assert "https://example.com/1" in formatted

    def test_build_parsing_prompt_basic(self):
        """Test prompt building with minimal info"""
        service = LLMParsingService(api_key="test-key")
        prompt = service._build_parsing_prompt("Results...", location="", age_preference=None)

        assert "extracts structured data" in prompt
        assert "kids activities" in prompt
        assert "JSON" in prompt

    def test_build_parsing_prompt_with_context(self):
        """Test prompt building with full context"""
        service = LLMParsingService(api_key="test-key")
        prompt = service._build_parsing_prompt(
            "Results...",
            location="San Francisco, CA",
            age_preference="ages 5-8"
        )

        assert "San Francisco, CA" in prompt
        assert "ages 5-8" in prompt
