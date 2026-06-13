import os
import json
import json5
import logging
from typing import Optional
from anthropic import Anthropic
from app.models.activity import SearchResult, Activity, ParsedActivities

logger = logging.getLogger(__name__)


class LLMParsingService:
    """
    Service for parsing raw search results into structured activity data using Claude.
    Uses Claude Haiku for cost-effective and fast parsing.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM parsing service.

        Args:
            api_key: Anthropic API key. If not provided, reads from ANTHROPIC_API_KEY env var.

        Raises:
            ValueError: If no API key is provided or found in environment.
        """
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError(
                "Anthropic API key not provided. Set ANTHROPIC_API_KEY environment variable."
            )
        self.client = Anthropic(api_key=key)
        self.model = "claude-haiku-4-5-20251001"

    def parse_activities(
        self,
        search_results: list[SearchResult],
        location: str = "",
        age_preference: Optional[str] = None
    ) -> ParsedActivities:
        """
        Parse raw search results into structured activity data using Claude.

        Args:
            search_results: List of SearchResult objects from Tavily
            location: Location context (e.g., "San Francisco, CA")
            age_preference: Optional age preference to guide parsing (e.g., "ages 5-8")

        Returns:
            ParsedActivities containing structured Activity objects

        Raises:
            ValueError: If parsing fails or Claude returns invalid response
        """
        # Format search results into a readable prompt
        formatted_results = self._format_results_for_prompt(search_results)

        # Build the prompt
        prompt = self._build_parsing_prompt(
            formatted_results, location, age_preference
        )

        try:
            # Call Claude with explicit JSON mode for structured output
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            # Extract the response text
            response_text = message.content[0].text

            # Parse the JSON response
            activities = self._parse_response(response_text)

            return activities

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude's JSON response: {str(e)}")
            raise ValueError(f"Claude returned invalid JSON: {str(e)}")
        except Exception as e:
            logger.error(f"LLM parsing failed: {str(e)}")
            raise ValueError(f"LLM parsing failed: {str(e)}")

    def _format_results_for_prompt(self, search_results: list[SearchResult]) -> str:
        """
        Format search results into a readable format for the prompt.

        Args:
            search_results: List of SearchResult objects

        Returns:
            Formatted string representation of results
        """
        formatted = []
        for i, result in enumerate(search_results, 1):
            formatted.append(
                f"Result {i}:\n"
                f"Title: {result.title}\n"
                f"URL: {result.url}\n"
                f"Content: {result.content}\n"
            )
        return "\n".join(formatted)

    def _build_parsing_prompt(
        self,
        formatted_results: str,
        location: str,
        age_preference: Optional[str]
    ) -> str:
        """
        Build the prompt for Claude to parse activities.

        Args:
            formatted_results: Pre-formatted search results
            location: Location context
            age_preference: Optional age preference

        Returns:
            Prompt string for Claude
        """
        age_context = f"\nUser's age preference: {age_preference}" if age_preference else ""

        return f"""You are a helpful assistant that extracts structured data about kids activities from web search results.

Location context: {location}{age_context}

Here are search results about kids activities:

{formatted_results}

Please parse these results and extract ONLY structured activities, camps, classes, and programs with specific enrollment, dates, and/or costs.

EXCLUDE: Parks, museums, zoos, generic attractions, or unstructured recreational areas. These are not what we're looking for.
FOCUS ON: Summer camps, VBS, sports camps, dance camps, music lessons, art classes, coding camps, and similar structured programs.

For each activity you identify, extract:
1. name: The name of the activity/camp/event
2. date: When it happens (e.g., "June 15-20, 2024" or "Rolling enrollment" or "Saturdays year-round")
3. age_range: IMPORTANT - Extract age range if mentioned in ANY way (e.g., "ages 5-8", "6-12 years old", "kindergarten to 3rd grade", "toddlers"). If not explicitly stated, infer from activity type (e.g., VBS is usually all ages 4+, preschool camps are 2-5)
4. cost: Cost information (e.g., "$500-$800", "Free", "Per session $25")
5. description: A brief one-sentence description
6. address: The PRIMARY/FIRST location only (e.g., "123 Main St, Atlanta, GA"). If multiple locations listed, extract only the first one. Do NOT list all locations.
7. link: The URL to the activity

Return ONLY a valid JSON object with this exact structure:
{{
  "activities": [
    {{
      "name": "activity name",
      "date": "date info or null",
      "age_range": "age range or null",
      "cost": "cost or null",
      "description": "brief description or null",
      "address": "physical address or location or null",
      "link": "url"
    }}
  ],
  "parsing_notes": "any notes about parsing challenges or null"
}}

If a field cannot be determined from the search results, use null instead of guessing.
Only include activities that are actually for kids (age < 18) AND are structured programs (camps, classes, lessons, programs).
EXCLUDE parks, museums, zoos, generic recreational areas - only include programs with actual enrollment/enrollment periods.
Extract all relevant activities from the search results, don't limit yourself.
IMPORTANT: Try hard to find the address/location in the content. Look for street addresses, city names, landmarks, or location descriptors.

CRITICAL: Ensure all strings in the JSON are properly escaped. If any string contains quotes, newlines, or special characters, escape them properly for valid JSON. Double-check that all string values are valid JSON strings.

FINAL CHECK: Before including an activity, ask: "Is this a structured program with enrollment/dates/costs?" If not, don't include it."""

    def _parse_response(self, response_text: str) -> ParsedActivities:
        """
        Parse Claude's JSON response into ParsedActivities object.

        Args:
            response_text: The text response from Claude

        Returns:
            ParsedActivities object

        Raises:
            json.JSONDecodeError: If response is not valid JSON
        """
        # Claude might wrap JSON in markdown code blocks, so extract it
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0].strip()
        else:
            json_str = response_text.strip()

        # Parse JSON using json5 (more lenient than strict json)
        # json5 handles common formatting issues like unescaped quotes
        try:
            data = json5.loads(json_str)
        except Exception as e:
            logger.error(f"json5 parsing failed: {str(e)}")
            logger.error(f"Claude's raw response (first 500 chars): {json_str[:500]}")
            try:
                data = json.loads(json_str)  # Fall back to strict JSON
            except Exception as e2:
                logger.error(f"Strict JSON also failed: {str(e2)}")
                logger.error(f"Full response: {json_str}")
                raise ValueError(f"Claude returned invalid JSON: {str(e2)}")

        # Convert to ParsedActivities using Pydantic validation
        return ParsedActivities(**data)
