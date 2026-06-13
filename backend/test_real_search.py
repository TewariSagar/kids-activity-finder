"""
Test the full activity search pipeline with real data
"""
import os
import sys
from dotenv import load_dotenv
from app.services.geolocation import GeolocationService
from app.services.search_service import TavilySearchService
from app.services.llm_service import LLMParsingService

load_dotenv()

print("=" * 70)
print("REAL ACTIVITY SEARCH: Atlanta Area (30052) - Ages 8 - Summer 2026")
print("=" * 70)

try:
    # Step 1: Geolocation
    print("\n[1/3] Converting zip code to coordinates...")
    geo_service = GeolocationService()
    coords = geo_service.get_coordinates("30052")
    print(f"✓ Location: {coords['address']}")
    print(f"  Coordinates: {coords['latitude']:.4f}, {coords['longitude']:.4f}")

    # Step 2: Search
    print("\n[2/3] Searching for summer activities (ages 8)...")
    search_service = TavilySearchService()
    query = search_service.build_search_query(
        location=coords['address'],
        age_range="age 8",
        activity_type="summer camps"
    )
    print(f"  Query: {query}")

    results = search_service.search_activities(query, max_results=10)
    print(f"✓ Found {results.result_count} search results from Tavily")

    # Show what Tavily found
    print("\n  Raw search results from Tavily:")
    for i, result in enumerate(results.results[:3], 1):
        print(f"\n    Result {i}: {result.title}")
        print(f"    URL: {result.url}")
        preview = result.content[:100].replace('\n', ' ')
        print(f"    Content: {preview}...")

    # Step 3: LLM Parsing
    print("\n[3/3] Parsing with Claude LLM...")
    llm_service = LLMParsingService()
    parsed = llm_service.parse_activities(
        results.results,
        location=coords['address'],
        age_preference="age 8"
    )
    print(f"✓ Claude extracted {len(parsed.activities)} structured activities")

    # Step 4: Filter by radius
    print("\n[4/4] Filtering by 8-mile radius...")
    from geopy.distance import geodesic

    filtered_activities = []
    for activity in parsed.activities:
        activity.distance_miles = None

        if activity.address:
            try:
                activity_coords = geo_service.get_coordinates(activity.address)
                is_within = geo_service.is_within_radius(
                    center_lat=coords["latitude"],
                    center_lon=coords["longitude"],
                    point_lat=activity_coords["latitude"],
                    point_lon=activity_coords["longitude"],
                    radius_miles=8
                )

                distance_km = geodesic(
                    (coords["latitude"], coords["longitude"]),
                    (activity_coords["latitude"], activity_coords["longitude"])
                ).kilometers
                distance_miles = distance_km / 1.609

                if is_within:
                    activity.distance_miles = round(distance_miles, 1)
                    filtered_activities.append(activity)
                    print(f"  ✓ {activity.name}: {distance_miles:.1f} miles (within radius)")
                else:
                    print(f"  ✗ {activity.name}: {distance_miles:.1f} miles (too far)")

            except Exception as e:
                print(f"  ? {activity.name}: Could not geocode address '{activity.address}'")
                filtered_activities.append(activity)
        else:
            print(f"  ? {activity.name}: No address found - including anyway")
            filtered_activities.append(activity)

    filtered_activities.sort(key=lambda a: a.distance_miles if a.distance_miles else float('inf'))
    print(f"\n✓ {len(filtered_activities)} activities within 8-mile radius")

    # Display results
    print("\n" + "=" * 70)
    print(f"ACTIVITIES WITHIN 8 MILES (Total: {len(filtered_activities)}):")
    print("=" * 70)

    if filtered_activities:
        for i, activity in enumerate(filtered_activities, 1):
            print(f"\n{i}. {activity.name}")
            if activity.distance_miles:
                print(f"   📍 Distance: {activity.distance_miles} miles")
            if activity.address:
                print(f"   📮 Address: {activity.address}")
            if activity.date:
                print(f"   📅 Date: {activity.date}")
            if activity.age_range:
                print(f"   👥 Age Range: {activity.age_range}")
            if activity.cost:
                print(f"   💰 Cost: {activity.cost}")
            if activity.description:
                print(f"   📝 Description: {activity.description}")
            print(f"   🔗 Link: {activity.link}")
    else:
        print("\nNo activities found within 8-mile radius. Check parsing notes:")
        print(f"Notes: {parsed.parsing_notes}")

    print("\n" + "=" * 70)
    print("WHAT JUST HAPPENED:")
    print("=" * 70)
    print(f"""
1. Tavily searched the web for: "{query}"
2. Found {results.result_count} web pages matching the query
3. Claude read those pages and extracted:
   - Activity names
   - Dates
   - Age ranges
   - Cost information
   - Links to activities

This shows your full system working end-to-end!
    """)

except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
