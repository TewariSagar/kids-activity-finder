"""
Quick script to test Tavily API and see the actual response structure.
Run this to understand what Tavily returns.
"""
import os
import json
from dotenv import load_dotenv
from tavily import TavilyClient

# Load .env file
load_dotenv()

# Load API key from .env
api_key = os.getenv("TAVILY_API_KEY")
if not api_key:
    print("ERROR: TAVILY_API_KEY not set in .env")
    exit(1)

client = TavilyClient(api_key=api_key)

# Make a test search
print("=" * 60)
print("Testing Tavily API Response Structure")
print("=" * 60)

query = "kids summer camps in San Francisco ages 5-8"
print(f"\nQuery: {query}\n")

response = client.search(query=query, max_results=3, search_depth="basic")

print("Full Response Object:")
print("-" * 60)
print(json.dumps(response, indent=2))

print("\n" + "=" * 60)
print("Breaking Down Individual Results:")
print("=" * 60)

for i, result in enumerate(response.get("results", []), 1):
    print(f"\nResult {i}:")
    print(f"  Title: {result.get('title')}")
    print(f"  URL: {result.get('url')}")
    print(f"  Source: {result.get('source')}")
    print(f"  Content length: {len(result.get('content', ''))} characters")
    print(f"  Content preview: {result.get('content', '')[:150]}...")

print("\n" + "=" * 60)
print("Key Observations:")
print("=" * 60)
print("""
1. Tavily returns a 'results' array with web pages
2. Each result has: title, url, content, source
3. Content is the actual page text (extracted by Tavily)
4. There's NO age-group filtering - Tavily just searches
5. Our Claude LLM does the filtering (only activities for kids)
6. Results include websites, articles, directories, etc.
""")
