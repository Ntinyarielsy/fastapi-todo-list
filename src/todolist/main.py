from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import create_db_and_tables
from .routes import router
from .users import router as auth_router
from .limiter import limiter

from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

app = FastAPI(
    title="To-Do List API",
    version="1.0.0",
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

app.include_router(router)
app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
  allow_origins = [
    "http://localhost:3000",  # frontend dev
    "http://127.0.0.1:8000",  # backend dev (if you test API directly)
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded. Try again later."},
    )