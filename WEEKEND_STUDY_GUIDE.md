# Weekend Study Guide 📚

Complete guide to studying this codebase and preparing for interviews.

## Friday Evening: Setup & Run Locally

### Goals
- Get everything running locally
- Understand the project structure
- Do a test search end-to-end

### Steps

**1. Backend Setup (15 min)**
```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python -m pytest tests/ -v
# Should see: 29 passed
```

**2. Start Backend Server (5 min)**
```bash
python -m uvicorn app.main:app --reload
# Visit http://localhost:8000/docs
# Explore the API in the Swagger UI
```

**3. Frontend Setup (15 min)** (in NEW terminal)
```bash
cd frontend
npm install
cp .env.example .env.local
npm start
# Should open http://localhost:3000
```

**4. Test a Search**
- Try: zip code 30052, radius 8 miles, age "8"
- Watch the API response come back
- See activities displayed on screen

**Reflection**: You have a fully functioning full-stack app!

---

## Saturday Morning: Understand the Backend (3 hours)

### Architecture Deep Dive

**Read in this order** (with comments added to README):

#### 1. Entry Point: `app/main.py` (10 min)
- FastAPI app initialization
- CORS middleware (allows frontend to call backend)
- Router inclusion (routes are in separate file)
- Health check endpoint

**Key concepts**:
- What is FastAPI? (Python framework like Flask/Django but faster)
- What is CORS? (Cross-Origin Resource Sharing - allows cross-domain calls)
- What is middleware? (Code that runs on every request)

**Interview Q**: "Why did you choose FastAPI?"
> FastAPI is built for async APIs, has automatic API documentation, and includes request validation with Pydantic. For this project, that meant faster development and fewer bugs.

#### 2. Routes: `app/api/routes.py` (20 min)
- Search endpoint orchestration
- Error handling (ValueError → 400, Exception → 500)
- Service composition
- Response model validation

**Key concepts**:
- Request/response models (Pydantic)
- HTTP status codes (400, 500, etc.)
- How services are called in sequence
- Error propagation

**Walk through the flow**:
```
POST /search
  ↓ validate input (Pydantic)
  ↓ geolocation_service.get_coordinates()
  ↓ search_service.search_activities()
  ↓ llm_service.parse_activities()
  ↓ filter by radius + sort
  ↓ return ActivitySearchResponse
```

#### 3. Services: `app/services/` (40 min)

**3a. Geolocation Service (15 min)**
- `get_coordinates()`: zip code → lat/long using Nominatim
- `is_within_radius()`: geodesic distance calculation
- Error handling: tries to geocode, raises ValueError if fails

**Key code**:
```python
location = self.geocoder.geocode(f"{zip_code}, USA")
if location is None:
    raise ValueError(f"Zip code {zip_code} not found")
```

**Interview Q**: "How do you calculate distance?"
> I use geodesic distance from geopy, which calculates great-circle distance on Earth's surface, not flat Euclidean distance. This is accurate for real-world geography.

**3b. Search Service (15 min)**
- `search_activities()`: calls Tavily API
- `build_search_query()`: constructs smart search strings
- Error handling: catches API errors, logs them

**Key code**:
```python
response = self.client.search(
    query=query,
    search_depth="basic",
    max_results=max_results,
)
```

**Interview Q**: "Why Tavily instead of Google Search?"
> Tavily extracts page content automatically, making it better for AI. Google Search API returns URLs only; you'd need to visit each site. This is slower and more complex.

**3c. LLM Service (15 min)**
- `parse_activities()`: calls Claude Haiku
- Prompt engineering: tells Claude exactly what to extract
- Response parsing: handles JSON in code blocks
- Pydantic validation: catches malformed responses

**Most important code**:
```python
message = self.client.messages.create(
    model="claude-haiku-4-5-20251001",
    messages=[{"role": "user", "content": prompt}]
)
```

The prompt (in `_build_parsing_prompt()`) is crucial. It tells Claude:
- What to extract (name, date, age, cost, address)
- Format to return (JSON)
- Edge cases (use null if missing, only kids activities)

**Interview Q**: "How do you ensure Claude returns valid JSON?"
> I include explicit formatting instructions in the prompt and wrap the response parsing to handle edge cases like markdown code blocks. I use Pydantic to validate the final structure.

#### 4. Models: `app/models/activity.py` (10 min)
- Pydantic models (type-safe data structures)
- Optional fields (can be null)
- Self-documenting code

```python
class Activity(BaseModel):
    name: str
    date: Optional[str] = None
    age_range: Optional[str] = None
    ...
```

**Why Pydantic?**
- Automatic validation (wrong type? Error!)
- Auto-generated API schema (swagger docs)
- Type safety (IDE autocomplete)

#### 5. Tests: `tests/` (20 min)
- Read test for each service
- Notice the mocking pattern
- See how error cases are tested

**Key pattern**:
```python
@patch("app.services.search_service.TavilyClient")
def test_search_activities_success(self, mock_client):
    mock_client.return_value.search.return_value = {...}
```

**Why mock?**
- Tests run in milliseconds (not seconds)
- Don't burn API quota
- Tests pass offline
- Focus on your code logic, not third-party APIs

---

## Saturday Afternoon: Understand the Frontend (2 hours)

### React Deep Dive

**Read in this order**:

#### 1. App.js (15 min)
- Main component managing state
- `useState` for activities, loading, error, searchInfo
- `handleSearch()` makes API call
- Conditional rendering (show form, then results, or errors)

**Key React concepts**:
- **State**: `useState` holds data (activities, loading status)
- **Props**: passed to child components
- **Conditional rendering**: `{loading && <div>Loading...</div>}`

**Flow**:
```
User types → SearchForm → handleSearch() → fetch API
API responds → setState(activities) → Results render
```

#### 2. SearchForm.js (15 min)
- Controlled component (React state = form data)
- `handleChange()` updates state on each input
- `handleSubmit()` validates then calls onSearch()
- Disabled inputs while loading

**Key pattern - Controlled Component**:
```javascript
const [formData, setFormData] = useState({zip_code: '', ...});

<input
  value={formData.zip_code}
  onChange={(e) => setFormData({...formData, zip_code: e.target.value})}
/>
```

Why? React knows the true source of truth (state). Not the DOM.

#### 3. ResultsDisplay.js (10 min)
- Maps activities array to ActivityCard components
- `{activities.map((activity, index) => <ActivityCard ... />)}`

**Key concept - array.map()**:
```javascript
activities.map((activity, index) => 
  <ActivityCard key={index} activity={activity} />
)
```

This creates a new ActivityCard component for each activity. `key` helps React track which element is which.

#### 4. ActivityCard.js (10 min)
- Reusable component for each activity
- Receives activity as prop
- Conditional rendering: show field only if it exists

```javascript
{activity.distance_miles && (
  <span className="distance-badge">
    📍 {activity.distance_miles} mi
  </span>
)}
```

#### 5. CSS (10 min)
- CSS Grid for responsive layout
- Flexbox for card layouts
- Mobile-first (responsive at bottom of files)

**Key CSS patterns**:
```css
/* Grid of cards that wraps */
.activities-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

/* Mobile: 1 column */
@media (max-width: 768px) {
  .activities-grid {
    grid-template-columns: 1fr;
  }
}
```

---

## Saturday Evening: Architecture & Design Decisions (1.5 hours)

### Read These Files in Order

1. **README.md** — Overview and system flow
2. **Design Decisions & Trade-offs** section — Why each choice

### Interview Prep: Practice Explaining

For each design decision, practice saying:

**"Why FastAPI?"**
> FastAPI is built for async operations and includes automatic API documentation with Swagger UI. It's faster to develop with than Django, and the automatic validation with Pydantic catches bugs early.

**"Why Claude instead of regex?"**
> Web data is unstructured and varies widely. Regex would be brittle—every new website format would break the parser. Claude understands natural language, so it handles variations. For this task, Haiku is fast enough and costs only $0.001 per request.

**"Why service-oriented architecture?"**
> Each service (geolocation, search, LLM) does one job well. This makes testing easier (mock each service independently), maintenance easier (change one without affecting others), and reusability easier (use services in multiple endpoints).

**"How would you scale this?"**
> For 10x traffic, I'd add caching (Redis) for zip code lookups (they don't change). I'd make searches async with Celery so the API returns instantly and processes in background. I'd add a database to cache results for popular searches. For geographic scaling, I'd use CloudFront's edge locations to cache static assets closer to users.

**"What's a limitation?"**
> Tavily searches public web only—if a camp doesn't have a website, we won't find it. For production, I'd consider scraping popular camp directories or integrating with booking platforms. Also, Claude sometimes misses fields or makes small errors. This is acceptable for MVP but would need review in production.

---

## Sunday: Deployment Prep (2 hours)

### Read DEPLOYMENT.md carefully

Understand each step:
1. Build React (`npm run build`)
2. Deploy backend to Lambda (`serverless deploy`)
3. Deploy frontend to S3 (`aws s3 sync`)
4. Set up CloudFront for caching

### Practice Explaining Deployment

**"How is this deployed?"**
> Backend runs on AWS Lambda (serverless), exposed via API Gateway. The API auto-scales and we only pay for requests. Frontend is built with React, deployed to S3, and cached globally with CloudFront. Total cost is ~$5-10/month.

**"Why Lambda instead of EC2?"**
> Lambda means no servers to manage. Pay per request, not per hour. For an app like this with spiky traffic, Lambda is more cost-effective. The trade-off is a cold start delay (first request takes 1-2 seconds), but we accept that.

**"Why S3 + CloudFront?"**
> S3 is cheap (~$0.023/GB). CloudFront caches everything at edge locations globally, so users get fast loads from the closest data center. This is the standard pattern for static frontends.

---

## Sunday Evening: Final Prep (1 hour)

### Create a "Tell Me About Your Project" Script

Practice saying this in 2 minutes:

> "I built an AI-powered activity finder for my portfolio. It solves a real problem: parents struggle to find age-appropriate activities near them. 
>
> Here's how it works: A user enters their zip code, search radius, and child's age. The app searches the web with Tavily API, which finds activities across hundreds of websites. Then Claude—my LLM—parses the unstructured web data into clean structured information: name, date, age range, cost, and address. Finally, I filter results by actual geographic distance and display them in a nice React UI.
>
> Technical stack: FastAPI backend, React frontend, AWS Lambda for deployment. All 29 tests pass. Code is clean, well-commented, and uses service-oriented architecture.
>
> For a project I'd finish in a weekend, I learned a lot about API design, prompt engineering, and full-stack development."

### Create Resume Bullet Points

- Built full-stack AI activity finder (FastAPI + React + Claude) with 29 passing tests
- Implemented service-oriented architecture separating geolocation, web search, and LLM parsing concerns
- Used Claude Haiku for cost-effective LLM parsing of unstructured web results into structured activity data
- Deployed backend to AWS Lambda + API Gateway, frontend to S3 + CloudFront (serverless architecture)
- Integrated Tavily web search API and implemented geodesic distance filtering for location-based results

### Study These Interview Questions

1. "Walk me through your codebase"
2. "What was the hardest part?"
3. "How would you scale this?"
4. "What design decisions did you make?"
5. "What trade-offs did you accept?"
6. "How would you test this?"
7. "What would you add next?"

---

## Summary: What You Should Know

### Core Architecture
- How request flows from frontend → backend → services → APIs
- What each service does and why it's separate
- How errors propagate back to user

### Tech Choices & Trade-offs
- Why FastAPI (auto-docs, async, validation)
- Why Claude (better than regex for unstructured data)
- Why Tavily (AI-optimized, not just URLs)
- Why Haiku (cost-effective for parsing)
- Why serverless (no server management, pay per request)

### Key Concepts
- REST API design (request models, response models, status codes)
- React component architecture (props, state, conditional rendering)
- Service pattern (separation of concerns, testability)
- Prompt engineering (guiding LLM behavior)
- Testing with mocks (fast, reliable, no API quota)
- Pydantic models (type safety, validation)

### Interview Ready
- Can explain the system in 2 minutes
- Can defend each technology choice
- Can discuss scaling challenges
- Can talk about trade-offs
- Can walk through code confidently

---

## Checklist

Use this to track your weekend:

**Friday Evening**
- [ ] Setup backend locally
- [ ] Run 29 tests (should pass)
- [ ] Start backend server
- [ ] Setup frontend
- [ ] Test end-to-end search

**Saturday Morning**
- [ ] Read app/main.py with comments
- [ ] Read app/api/routes.py
- [ ] Understand geolocation service
- [ ] Understand search service  
- [ ] Understand LLM service
- [ ] Read models/activity.py
- [ ] Study test files

**Saturday Afternoon**
- [ ] Read App.js - understand state flow
- [ ] Read SearchForm.js - understand forms
- [ ] Read ResultsDisplay.js
- [ ] Read ActivityCard.js
- [ ] Study CSS Grid/responsive design

**Saturday Evening**
- [ ] Read README.md architecture section
- [ ] Study design decisions
- [ ] Practice explaining each choice
- [ ] Make notes on interview answers

**Sunday**
- [ ] Read DEPLOYMENT.md
- [ ] Understand deployment steps
- [ ] Practice architecture explanation (2 min)
- [ ] Create resume bullets
- [ ] Practice interview questions
- [ ] Prepare "tell me about your project" script

**Done!**
- [ ] Add project link to resume
- [ ] Update GitHub with all code
- [ ] Feel confident explaining system
- [ ] Ready for interviews

---

**Remember**: This is your project. You built it. You understand it. That's powerful in interviews.

Good luck! 🚀
