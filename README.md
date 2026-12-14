# RoamAI

AI assisted travel planner. Enter a destination, trip length, budget, travelers, interests, and pace, and get an editable day by day itinerary with a map and budget breakdown.

**Stack:** FastAPI, SQLAlchemy, PostgreSQL, Next.js, TypeScript, Tailwind CSS, pytest, GitHub Actions

**Status:** in progress

## Run locally

Database:

    docker compose up -d

API:

    cd apps/api
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pytest -v
    uvicorn app.main:app --reload

Then open http://localhost:8000/health

Web:

    cd apps/web
    npm install
    npm run dev

Then open http://localhost:3000
