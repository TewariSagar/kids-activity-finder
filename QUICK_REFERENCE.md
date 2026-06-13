# Quick Reference Card 📋

Save this for interview prep. Print it out if needed.

## The Pitch (30 seconds)

> "I built an AI-powered activity finder that helps parents find local kids activities. It combines web search (Tavily API) with LLM parsing (Claude) and geolocation to find age-appropriate activities within a user's radius. 60 lines of business logic. 29 passing tests. Deployed to AWS."

## Architecture in One Diagram

```
User Search
    ↓
Zip Code → [Geolocation] → Lat/Long
    ↓
Location + Query → [Tavily Search] → 10 webpages
    ↓
Raw HTML → [Claude LLM] → Structured data
    ↓
Results → [Radius Filter] → Activities ≤ 8 miles
    ↓
React UI → Display cards
```

## Tech Stack at a Glance

| Component | Tech | Cost | Why |
|-----------|------|------|-----|
| Backend | FastAPI + Python | Free | Async, auto-docs, validation |
| Frontend | React 18 | Free | Components, hot reload |
| Web Search | Tavily API | $0.002/search | AI-optimized |
| LLM | Claude Haiku | $0.001/search | Smart parsing, cheap |
| Geolocation | Geopy | Free | Geodesic math, accurate |
| Deployment | Lambda + S3 | $5-10/mo | Serverless, scalable |
| Testing | Pytest | Free | Mock-based, fast |

**Total Cost**: ~$3 per 1000 searches

## File Map (Where to Find Things)

```
Backend Logic:
  GET /search       → app/api/routes.py:search_activities()
  Zip → Coords      → app/services/geolocation.py
  Query Search      → app/services/search_service.py
  Parse Results     → app/services/llm_service.py
  Data Models       → app/models/activity.py

Frontend UI:
  Main App          → frontend/src/App.js
  Search Form       → frontend/src/components/SearchForm.js
  Results List      → frontend/src/components/ResultsDisplay.js
  Activity Card     → frontend/src/components/ActivityCard.js

Tests:
  Geolocation       → backend/tests/test_geolocation.py (5 tests)
  Search Service    → backend/tests/test_search_service.py (9 tests)
  LLM Service       → backend/tests/test_llm_service.py (9 tests)
  API Routes        → backend/tests/test_routes.py (6 tests)
```

## Key Code Snippets

### Service Pattern
```python
class MyService:
    def __init__(self, api_key=None):
        self.client = Client(api_key or os.getenv("API_KEY"))
    
    def do_something(self, data):
        # Validate
        if not data:
            raise ValueError("Data required")
        # Call API
        result = self.client.call(data)
        # Transform & return
        return SomeModel(**result)
```

### React Component Pattern
```javascript
function MyComponent({ data }) {
  const [state, setState] = useState(initialValue);
  
  const handleAction = async (input) => {
    setState("loading");
    try {
      const response = await fetch(url, {method: "POST", body: input});
      setState(response);
    } catch (err) {
      setState("error");
    }
  };
  
  return (
    <div>
      {state === "loading" && <p>Loading...</p>}
      {state.data && <Card data={state.data} />}
      {state === "error" && <p>Error</p>}
    </div>
  );
}
```

### Pydantic Model
```python
class Activity(BaseModel):
    name: str                          # Required
    date: Optional[str] = None         # Optional (can be null)
    age_range: Optional[str] = None
    cost: Optional[str] = None
    address: Optional[str] = None
    distance_miles: Optional[float] = None
    link: str                          # Required
```

### Mocking Pattern (Testing)
```python
@patch("app.services.search_service.TavilyClient")
def test_search(self, mock_client):
    # Setup mock to return fake data
    mock_client.return_value.search.return_value = {"results": [...]}
    
    # Run code
    service = SearchService(api_key="test")
    result = service.search_activities("query")
    
    # Assert
    assert len(result.results) == 1
```

## Design Decisions Explained

| Decision | Why | Alternative | Trade-off |
|----------|-----|-------------|-----------|
| Service layer | Testability, reusability | Monolithic | More files |
| Pydantic models | Type safety, validation | Raw dicts | Boilerplate |
| Claude Haiku | Cost-effective, fast | Opus | Less capable |
| Tavily search | AI-friendly, extracts content | Google Search API | Fewer results |
| Lambda | No server mgmt, pay per request | EC2 instance | Cold start delay |
| Geopy geodesic | Accurate real-world distance | Pythagorean math | Slower |

## Interview Questions → Your Answers

**Q: What does your app do?**
> User enters zip code, we search the web for kids activities, parse results with Claude, filter by distance, show on screen.

**Q: Why these technologies?**
> FastAPI is fast and auto-generates docs. Claude understands natural language better than regex. Tavily extracts page content automatically. Lambda means no servers to manage.

**Q: What was hardest?**
> Prompt engineering. Claude sometimes misses fields or adds hallucinations. I added validation with Pydantic and test cases to catch errors.

**Q: How would you scale?**
> Add Redis caching for zip code lookups. Make searches async. Add database for popular searches. Use CloudFront for static caching.

**Q: What are limitations?**
> Tavily only finds activities with websites. Claude sometimes makes mistakes. Response time is ~3 seconds (could be 1s with optimizations). Cost is ~$0.003 per search.

**Q: Tests?**
> 29 tests covering all services and routes. All mocked—no real API calls. Tests run in 0.45 seconds.

## Commands You Need

```bash
# Backend
source venv/bin/activate                     # Activate Python env
python -m pytest tests/ -v                   # Run tests
python -m uvicorn app.main:app --reload     # Start server
python test_real_search.py                   # Test with real APIs

# Frontend
npm install                                  # Install deps
npm start                                    # Dev server (http://localhost:3000)
npm run build                                # Build for production

# Deployment
serverless deploy                            # Deploy backend to Lambda
aws s3 sync build/ s3://bucket/ --delete   # Deploy frontend to S3
```

## Project Stats

- **Lines of Code**: ~1,500 (mostly comments & docstrings)
- **Business Logic**: ~60 lines (the 3 services)
- **Tests**: 29 (100% passing)
- **Components**: 4 (SearchForm, ResultsDisplay, ActivityCard, App)
- **API Endpoints**: 2 (/search, /health)
- **External APIs**: 2 (Tavily, Anthropic)
- **Development Time**: 1 weekend
- **Deployment**: 30 minutes

## Things to Practice Saying

1. **System architecture**: "Zip code → geolocation → web search → LLM parsing → distance filter → UI"

2. **Why separate services**: "Each service does one job. Geolocation doesn't know about search. Search doesn't know about LLM. This makes testing easy (mock each) and code reusable."

3. **Why Pydantic**: "Type safety. Automatic validation. Self-documenting. IDE autocomplete."

4. **Why mocking**: "Tests run in milliseconds instead of seconds. Don't burn API quota. Don't fail if services are down. Focus on testing my code, not third-party APIs."

5. **Why React**: "Components are reusable. Hot reload during development. Easy state management. Popular in industry."

## Red Flags to Avoid in Interview

❌ "I built this alone" → ✅ "I built this solo to understand full-stack"  
❌ "Everything works perfectly" → ✅ "Works well for MVP, would improve X for production"  
❌ "I used this because it's popular" → ✅ "I chose this because of X benefit with Y trade-off"  
❌ "I didn't test it" → ✅ "29 tests covering all critical paths"  
❌ "It doesn't scale" → ✅ "For MVP it works; to scale I would add X"

## What Makes This Strong on Resume

✅ End-to-end (frontend + backend + deployment)  
✅ Real APIs (Tavily, Claude, AWS)  
✅ Tests (29 passing tests)  
✅ Architecture (service layer, separation of concerns)  
✅ Trade-off thinking (Haiku vs Opus, Tavily vs Google, etc)  
✅ Learning demonstrated (multiple languages, concepts)  
✅ Production-ready thinking (error handling, logging, config)

## Your One-Minute Elevator Pitch

> "I'm passionate about full-stack development. I built an activity finder that uses AI to search the web and find local kids camps. It's a complete system: FastAPI backend on Lambda, React frontend on S3, Claude for smart parsing. 29 tests, deployed to AWS. I'm proud of the architecture—each service has one job, making it testable and scalable. Happy to walk through the code."

---

**Last tip**: You built this. You understand it better than anyone. That's your superpower in interviews. Confidence comes from knowing your code inside and out. ✨
