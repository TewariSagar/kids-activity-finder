from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import logging

logger = logging.getLogger(__name__)


class GeolocationService:
    """
    Service for converting zip codes to coordinates and calculating distances.
    Uses OpenStreetMap/Nominatim for free geocoding.
    """

    def __init__(self):
        # Nominatim requires a user_agent for requests
        self.geocoder = Nominatim(user_agent="kids-activity-finder")

    def get_coordinates(self, zip_code: str) -> dict:
        """
        Convert a US zip code to latitude and longitude.

        Args:
            zip_code: US zip code (e.g., "94102")

        Returns:
            dict with 'latitude' and 'longitude' keys

        Raises:
            ValueError: If zip code cannot be geocoded
        """
        try:
            # Nominatim needs the full query format
            location = self.geocoder.geocode(f"{zip_code}, USA")

            if location is None:
                raise ValueError(f"Zip code {zip_code} not found")

            return {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "address": location.address  # Optional: useful for debugging
            }
        except Exception as e:
            logger.error(f"Geocoding failed for zip code {zip_code}: {str(e)}")
            raise ValueError(f"Failed to geocode zip code {zip_code}: {str(e)}")

    def is_within_radius(
        self,
        center_lat: float,
        center_lon: float,
        point_lat: float,
        point_lon: float,
        radius_miles: float
    ) -> bool:
        """
        Check if a point is within a given radius from a center point.

        Args:
            center_lat: Center latitude
            center_lon: Center longitude
            point_lat: Point latitude to check
            point_lon: Point longitude to check
            radius_miles: Radius in miles

        Returns:
            True if point is within radius, False otherwise
        """
        # geodesic calculates great-circle distance
        # Returns distance in kilometers by default
        distance_km = geodesic(
            (center_lat, center_lon),
            (point_lat, point_lon)
        ).kilometers

        # Convert radius to kilometers (1 mile ≈ 1.609 km)
        radius_km = radius_miles * 1.609

        return distance_km <= radius_km
