import pytest
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@patch("app.api.routes.LLMParsingService")
@patch("app.api.routes.TavilySearchService")
@patch("app.api.routes.GeolocationService")
def test_search_activities_success(
    mock_geolocation_service,
    mock_search_service,
    mock_llm_service
):
    """Test successful activity search"""
    # Setup mocks
    mock_geolocation_instance = Mock()
    mock_geolocation_instance.get_coordinates.return_value = {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "address": "San Francisco, California"
    }
    mock_geolocation_service.return_value = mock_geolocation_instance

    mock_search_instance = Mock()
    mock_search_instance.build_search_query.return_value = "kids activities near San Francisco"
    mock_search_result = Mock()
    mock_search_result.results = []
    mock_search_result.result_count = 0
    mock_search_instance.search_activities.return_value = mock_search_result
    mock_search_service.return_value = mock_search_instance

    mock_llm_instance = Mock()
    mock_parsed = Mock()
    mock_parsed.activities = []
    mock_llm_instance.parse_activities.return_value = mock_parsed
    mock_llm_service.return_value = mock_llm_instance

    # Make request
    response = client.post(
        "/search",
        json={
            "zip_code": "94102",
            "radius_miles": 10
        }
    )

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["zip_code"] == "94102"
    assert data["location"] == "San Francisco, California"
    assert data["total_found"] == 0
    assert isinstance(data["activities"], list)


@patch("app.api.routes.LLMParsingService")
@patch("app.api.routes.TavilySearchService")
@patch("app.api.routes.GeolocationService")
def test_search_activities_invalid_zip(
    mock_geolocation_service,
    mock_search_service,
    mock_llm_service
):
    """Test search with invalid zip code"""
    mock_geolocation_instance = Mock()
    mock_geolocation_instance.get_coordinates.side_effect = ValueError("Zip code not found")
    mock_geolocation_service.return_value = mock_geolocation_instance

    response = client.post(
        "/search",
        json={
            "zip_code": "INVALID",
            "radius_miles": 10
        }
    )

    assert response.status_code == 400
    assert "not found" in response.json()["detail"].lower()


def test_search_activities_invalid_radius():
    """Test search with invalid radius"""
    response = client.post(
        "/search",
        json={
            "zip_code": "94102",
            "radius_miles": 0  # Invalid: must be >= 1
        }
    )

    assert response.status_code == 422  # Validation error


def test_search_activities_missing_zip():
    """Test search without required zip code"""
    response = client.post(
        "/search",
        json={
            "radius_miles": 10
            # missing zip_code
        }
    )

    assert response.status_code == 422  # Validation error


@patch("app.api.routes.LLMParsingService")
@patch("app.api.routes.TavilySearchService")
@patch("app.api.routes.GeolocationService")
def test_search_activities_with_optional_params(
    mock_geolocation_service,
    mock_search_service,
    mock_llm_service
):
    """Test search with optional age_range and activity_type parameters"""
    # Setup mocks
    mock_geolocation_instance = Mock()
    mock_geolocation_instance.get_coordinates.return_value = {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "address": "San Francisco, CA"
    }
    mock_geolocation_service.return_value = mock_geolocation_instance

    mock_search_instance = Mock()
    mock_search_instance.build_search_query.return_value = "query"
    mock_search_result = Mock()
    mock_search_result.results = []
    mock_search_instance.search_activities.return_value = mock_search_result
    mock_search_service.return_value = mock_search_instance

    mock_llm_instance = Mock()
    mock_parsed = Mock()
    mock_parsed.activities = []
    mock_llm_instance.parse_activities.return_value = mock_parsed
    mock_llm_service.return_value = mock_llm_instance

    # Make request with optional params
    response = client.post(
        "/search",
        json={
            "zip_code": "94102",
            "radius_miles": 15,
            "age_range": "ages 5-8",
            "activity_type": "summer camps"
        }
    )

    assert response.status_code == 200
    # Verify build_search_query was called with the optional params
    mock_search_instance.build_search_query.assert_called_once()
    call_kwargs = mock_search_instance.build_search_query.call_args[1]
    assert call_kwargs["age_range"] == "ages 5-8"
    assert call_kwargs["activity_type"] == "summer camps"
