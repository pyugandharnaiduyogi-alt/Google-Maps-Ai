# Google Maps AI - Intelligent Road Trip Planner

A demo-first full-stack travel planning application based on the supplied problem statement.

## What it does

- Converts natural-language trip requests into structured itineraries.
- Uses verified Google Maps MCP data when credentials are configured.
- Falls back to clearly labeled demo recommendations without credentials.
- Supports account registration, login, saved trips, editing, and deletion.
- Stores data in SQLite by default or PostgreSQL through `DATABASE_URL`.
- Includes an optional Google ADK agent entry point.

## Architecture

```text
Next.js / React frontend
        |
        | REST + Bearer token
        v
FastAPI backend
  |- Authentication and ownership checks
  |- Pydantic request/response validation
  |- SQLAlchemy persistence
  |- Gemini / demo itinerary generator
  |- Google Maps MCP client
  `- Optional Google ADK agent
```

## Run locally

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open http://localhost:3000. The frontend, backend API, and API docs share this one origin:

- UI: http://localhost:3000
- API: http://localhost:3000/api
- API docs: http://localhost:3000/docs

## Configuration

The project runs in demo mode by default. Configure `backend/.env` for live integrations:

```env
DEMO_MODE=false
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-2.5-flash
MAPS_MCP_ENABLED=true
MAPS_MCP_URL=https://mapstools.googleapis.com/mcp
MAPS_MCP_AUTH_HEADER=Authorization
MAPS_MCP_AUTH_VALUE=Bearer your_oauth_token
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/travel_planner
```

For PostgreSQL, start the included service:

```bash
docker compose up -d postgres
```

Then set `DATABASE_URL` to the value shown in `.env.example`.

## Security and accuracy

- Passwords are hashed with bcrypt.
- JWTs are signed with a configurable secret.
- Saved-trip endpoints enforce ownership.
- Demo recommendations are illustrative and must not be presented as live places or prices.
- Live Google Maps data requires valid Maps MCP authentication.

