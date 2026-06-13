from pydantic import BaseModel
from typing import List, Optional


class SearchResult(BaseModel):
    """A raw search result from Tavily API"""
    title: str
    url: str
    content: str
    source: str


class ActivitySearchResults(BaseModel):
    """Structured response from search service"""
    query: str
    results: List[SearchResult]
    result_count: int


class Activity(BaseModel):
    """A parsed and structured activity"""
    name: str
    date: Optional[str] = None  # e.g., "June 15-20, 2024" or "Rolling enrollment"
    age_range: Optional[str] = None  # e.g., "ages 6-12"
    cost: Optional[str] = None  # e.g., "$500-$800" or "Free"
    description: Optional[str] = None  # Short description
    address: Optional[str] = None  # e.g., "123 Main St, Atlanta, GA"
    distance_miles: Optional[float] = None  # Distance from search center (if calculable)
    link: str  # URL to the activity


class ParsedActivities(BaseModel):
    """Collection of parsed activities from search results"""
    activities: List[Activity]
    parsing_notes: Optional[str] = None  # Any notes about parsing issues
