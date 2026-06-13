# Setup Instructions: Kids Activity Finder

Complete setup guide for local development and understanding the codebase.

## 1. Prerequisites

Check you have everything:

```bash
# Python version
python3 --version  # Should be 3.9+

# Node version (install if missing)
node --version     # Should be v16+
npm --version
```

If Node is missing: https://nodejs.org/

## 2. Backend Setup

### Clone & Enter Directory
```bash
cd /Users/maggietewari/Desktop/kids-activity-finder/backend
```

### Create Virtual Environment
```bash
python3 -m venv venv
```

**What this does:**
- Creates isolated Python environment in `venv/` folder
- Prevents package conflicts with system Python
- Later, we "activate" this to use its Python

### Activate Environment
```bash
source venv/bin/activate
```

**Signs it worked:**
- Shell prompt shows `(venv)` prefix
- `which python` returns path to `venv/bin/python`

### Install Dependencies
```bash
pip install -r requirements.txt
```

**What this does:**
- Reads `requirements.txt` file
- Installs each package at specified version
- Takes ~2 minutes

### Create .env File

Copy template:
```bash
cp .env.example .env
```

Edit `.env` with your API keys:
```
TAVILY_API_KEY=your_actual_key_here
ANTHROPIC_API_KEY=your_actual_key_here
```

### Run Tests
```bash
python -m pytest tests/ -v
```

**Expected output:**
```
29 passed in 0.45s
```

All 29 tests should pass!

### Start Local Server
```bash
python -m uvicorn app.main:app --reload
```

**What this command does:**
- `python -m uvicorn` = use Python's uvicorn module
- `app.main:app` = find FastAPI app in app/main.py
- `--reload` = restart server when you change code

**Signs it's running:**
```
Uvicorn running on http://127.0.0.1:8000
```

Visit `http://localhost:8000/docs` for interactive API explorer!

## 3. Frontend Setup

In a NEW terminal (keep backend running):

```bash
cd /Users/maggietewari/Desktop/kids-activity-finder/frontend
```

### Install Dependencies
```bash
npm install
```

**What this does:**
- Reads `package.json`
- Downloads React, build tools, dev dependencies
- Creates `node_modules/` folder
- Creates `package-lock.json`

### Create Environment File
```bash
cp .env.example .env.local
```

Edit `.env.local`:
```
REACT_APP_API_URL=http://localhost:8000
```

### Start Development Server
```bash
npm start
```

**What this does:**
- Starts webpack dev server on port 3000
- Watches for file changes (hot reload)
- Opens browser automatically

**Expected output:**
```
Compiled successfully!
Local: http://localhost:3000
```

Visit `http://localhost:3000` and try a search!

## 4. Project Structure Overview

```
kids-activity-finder/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app setup
│   │   ├── api/routes.py        # HTTP endpoints
│   │   ├── services/            # Business logic
│   │   │   ├── geolocation.py   # Zip → coords
│   │   │   ├── search_service.py # Tavily search
│   │   │   └── llm_service.py   # Claude parsing
│   │   └── models/activity.py   # Pydantic data models
│   ├── tests/                   # Test files (29 tests)
│   ├── requirements.txt         # Python dependencies
│   ├── wsgi.py                  # Lambda handler
│   └── serverless.yml           # AWS deployment config
│
├── frontend/
│   ├── src/
│   │   ├── index.js            # React entry point
│   │   ├── App.js              # Main app component
│   │   ├── App.css             # Global styles
│   │   └── components/
│   │       ├── SearchForm.js    # Search input form
│   │       ├── ResultsDisplay.js # Results list
│   │       └── ActivityCard.js  # Individual activity card
│   ├── public/
│   │   └── index.html          # HTML template
│   ├── package.json            # Node dependencies
│   └── .env.local              # API URL config
│
└── README.md, DEPLOYMENT.md, SETUP_INSTRUCTIONS.md
```

## 5. Understanding the Flow

### User searches for activities:

1. **Frontend (React)** — User enters zip code, radius, age
2. **HTTP POST** to `http://localhost:8000/search`
3. **Backend (FastAPI)** receives request
4. **Geolocation Service** — Converts zip → lat/long
5. **Search Service** — Calls Tavily API to find webpages
6. **LLM Service** — Claude parses results → structured activities
7. **Filter by radius** — Only activities within search radius
8. **Response** — JSON back to frontend
9. **Frontend displays** — Activity cards with info

### Example Request:
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"zip_code":"94102","radius_miles":10,"age_range":"ages 5-8"}'
```

## 6. Key Files to Study

For interview prep, understand these:

1. **`backend/app/main.py`** — FastAPI setup, CORS, middleware
2. **`backend/app/api/routes.py`** — Main search endpoint logic
3. **`backend/app/services/`** — The three core services
4. **`frontend/src/App.js`** — React state management
5. **`frontend/src/components/SearchForm.js`** — Form handling
6. **`frontend/src/components/ActivityCard.js`** — Displaying results

## 7. Make a Code Change (Practice)

Try this to understand the flow:

1. Open `frontend/src/components/ActivityCard.js`
2. Change line with `Learn More →` to `🔗 View Website`
3. Save file
4. Browser hot-reloads automatically
5. Test a search to see the change

This shows:
- Hot reload in action (why we love React dev)
- Component reuse (ActivityCard used for each activity)
- CSS styling (feel free to modify `ActivityCard.css`)

## 8. Debugging Tips

### Backend Logs
When server is running, you'll see:
```
INFO:     GET http://localhost:8000/health
INFO:     Geocoding failed for zip code...
```

### Frontend Logs
In browser console (F12):
```
SearchForm.js:27 Searching: {zip_code: '94102', ...}
App.js:15 Found 8 activities
```

### Common Issues

**"Module not found" error:**
- Did you run `pip install -r requirements.txt`?
- Are you in the right venv? (check `(venv)` prefix)

**"Cannot GET /search":**
- Backend crashed or not running
- Check terminal where you started `uvicorn`
- See error message in that terminal

**React blank page:**
- Check browser console (F12 → Console tab)
- Check `REACT_APP_API_URL` in `.env.local`
- Did `npm install` complete successfully?

## 9. Ready for Interviews?

You should be able to explain:

- "What does your app do?" → User-friendly answer
- "How does it work?" → Technical flow (frontend → backend → services)
- "Why these technologies?" → Trade-offs and design decisions
- "What was challenging?" → Geolocation, LLM parsing, radius filtering
- "How would you scale it?" → Caching, async tasks, database
- "What would you add?" → User accounts, saved searches, notifications

Practice explaining with `DEPLOYMENT.md` and reviewing the code!

## 10. Next Steps

1. Run everything locally successfully
2. Test with different zip codes
3. Study the architecture diagrams in your head
4. Read through each service and understand the logic
5. Practice explaining the system
6. Deploy to AWS (see DEPLOYMENT.md)
7. Add to resume with live link
