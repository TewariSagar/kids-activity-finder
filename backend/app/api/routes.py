import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from app.services.geolocation import GeolocationService
from app.services.search_service import TavilySearchService
from app.services.llm_service import LLMParsingService
from app.models.activity import Activity

logger = logging.getLogger(__name__)
router = APIRouter()


class ActivitySearchRequest(BaseModel):
    """Request model for activity search"""
    zip_code: str = Field(..., description="US zip code (e.g., '94102')")
    radius_miles: int = Field(default=10, ge=1, le=100, description="Search radius in miles")
    age_range: Optional[str] = Field(
        default=None,
        description="Optional age preference (e.g., 'ages 5-8')"
    )
    activity_type: Optional[str] = Field(
        default=None,
        description="Optional activity type (e.g., 'summer camps')"
    )


class ActivitySearchResponse(BaseModel):
    """Response model for activity search"""
    zip_code: str
    location: str  # Full address from geolocation
    activities: list[Activity]
    total_found: int


@router.post("/search", response_model=ActivitySearchResponse)
async def search_activities(request: ActivitySearchRequest):
    """
    Search for kids activities near a zip code.

    Returns structured activity data by:
    1. Converting zip code to coordinates
    2. Searching the web for nearby activities
    3. Parsing results using Claude LLM
    """
    try:
        # Initialize services
        geolocation_service = GeolocationService()
        search_service = TavilySearchService()
        llm_service = LLMParsingService()

        # Step 1: Convert zip code to coordinates
        logger.info(f"Searching for activities near zip code {request.zip_code}")
        coords = geolocation_service.get_coordinates(request.zip_code)
        location_name = coords.get("address", f"{request.zip_code}")

        # Step 2: Build and execute search query
        query = search_service.build_search_query(
            location=location_name,
            age_range=request.age_range,
            activity_type=request.activity_type
        )
        logger.info(f"Executing search query: {query}")
        search_results = search_service.search_activities(query, max_results=15)

        # Step 3: Parse results using LLM
        logger.info(f"Parsing {search_results.result_count} search results with LLM")
        parsed = llm_service.parse_activities(
            search_results.results,
            location=location_name,
            age_preference=request.age_range
        )

        # Step 4: Filter by radius and calculate distances
        logger.info(f"Filtering {len(parsed.activities)} activities by {request.radius_miles}-mile radius")
        filtered_activities = []

        for activity in parsed.activities:
            # Activity MUST have an address to be included (strict filtering)
            if not activity.address:
                logger.debug(f"Excluding '{activity.name}' - no address found")
                continue

            try:
                activity_coords = geolocation_service.get_coordinates(activity.address)
                is_within = geolocation_service.is_within_radius(
                    center_lat=coords["latitude"],
                    center_lon=coords["longitude"],
                    point_lat=activity_coords["latitude"],
                    point_lon=activity_coords["longitude"],
                    radius_miles=request.radius_miles
                )

                # Calculate exact distance for sorting
                from geopy.distance import geodesic
                distance_km = geodesic(
                    (coords["latitude"], coords["longitude"]),
                    (activity_coords["latitude"], activity_coords["longitude"])
                ).kilometers
                distance_miles = distance_km / 1.609

                if is_within:
                    activity.distance_miles = round(distance_miles, 1)
                    filtered_activities.append(activity)
                else:
                    logger.debug(f"Activity '{activity.name}' is {distance_miles:.1f} miles away - outside radius")

            except Exception as e:
                # If geocoding fails, exclude activity (don't include it)
                logger.debug(f"Excluding '{activity.name}' - could not geocode address '{activity.address}': {str(e)}")
                continue

        # Sort by distance (closest first)
        filtered_activities.sort(key=lambda a: a.distance_miles if a.distance_miles else float('inf'))

        # Step 5: Return structured response
        return ActivitySearchResponse(
            zip_code=request.zip_code,
            location=location_name,
            activities=filtered_activities,
            total_found=len(filtered_activities)
        )

    except ValueError as e:
        # Expected errors (bad zip code, API failures, etc.)
        logger.warning(f"Search validation error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Unexpected errors
        logger.error(f"Search failed with unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Search failed. Please try again.")
