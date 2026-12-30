from fastapi import Request
from fastapi.responses import JSONResponse

from app.engine.errors import DestinationNotFound, ServiceUnavailable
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


@app.exception_handler(DestinationNotFound)
def destination_not_found(request: Request, exc: DestinationNotFound):
    return JSONResponse(status_code=404, content={"detail": "We couldn't find that destination"})


@app.exception_handler(ServiceUnavailable)
def service_unavailable(request: Request, exc: ServiceUnavailable):
    return JSONResponse(status_code=503, content={"detail": "A service we use is busy, try again in a minute"})
