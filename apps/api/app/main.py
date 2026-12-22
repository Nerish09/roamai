from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models.cache  # noqa: F401
import app.models.trip  # noqa: F401, registers the tables
from app.database import Base, engine
from app.routes import trips


@asynccontextmanager
async def lifespan(_: FastAPI):
    # shortcut: create_all only adds new tables, switch to Alembic migrations before changing existing ones
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="RoamAI API", lifespan=lifespan)
app.include_router(trips.router)


@app.get("/health")
def health():
    return {"status": "ok"}
