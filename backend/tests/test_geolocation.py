import pytest
from app.services.geolocation import GeolocationService


@pytest.fixture
def geolocation_service():
    """Fixture: creates a fresh GeolocationService for each test"""
    return GeolocationService()


def test_get_coordinates_valid_zip(geolocation_service):
    """Test that a valid zip code returns valid coordinates"""
    # San Francisco zip code
    result = geolocation_service.get_coordinates("94102")

    # Assert the result has the expected keys
    assert "latitude" in result
    assert "longitude" in result
    assert "address" in result

    # Assert coordinates are in reasonable range for San Francisco
    # (roughly between -122 and -123 longitude, 37-38 latitude)
    assert -123 < result["latitude"] < 38
    assert -124 < result["longitude"] < -122


def test_get_coordinates_invalid_zip(geolocation_service):
    """Test that an invalid zip code raises ValueError"""
    with pytest.raises(ValueError):
        geolocation_service.get_coordinates("XXXXX")


def test_is_within_radius_same_location(geolocation_service):
    """Test distance when both points are the same"""
    # Same point should always be within any radius
    result = geolocation_service.is_within_radius(
        center_lat=37.7749,
        center_lon=-122.4194,
        point_lat=37.7749,
        point_lon=-122.4194,
        radius_miles=5
    )
    assert result is True


def test_is_within_radius_nearby(geolocation_service):
    """Test distance for nearby points (should be within radius)"""
    # San Francisco (37.7749, -122.4194) to nearby point
    # roughly 1 mile away
    result = geolocation_service.is_within_radius(
        center_lat=37.7749,
        center_lon=-122.4194,
        point_lat=37.7849,  # Slightly north
        point_lon=-122.4194,
        radius_miles=5
    )
    assert result is True


def test_is_within_radius_far(geolocation_service):
    """Test distance for far points (should be outside radius)"""
    # San Francisco to Los Angeles is ~350 miles
    result = geolocation_service.is_within_radius(
        center_lat=37.7749,  # San Francisco
        center_lon=-122.4194,
        point_lat=34.0522,  # Los Angeles
        point_lon=-118.2437,
        radius_miles=50  # Only 50 miles
    )
    assert result is False
