from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from backend.database import init_db
from backend.routes.roadmap import router as roadmap_router

load_dotenv()

CORS_ORIGINS = [o.strip() for o in os.getenv(
    "CORS_ORIGINS",
    "http://127.0.0.1:5500,http://localhost:5500,http://localhost:3000"
).split(",")]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()   # create tables on startup if missing
    yield


app = FastAPI(
    title="SkillPath API",
    description="AI-powered career roadmap generator — FastAPI + MySQL + Gemini",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(roadmap_router)


@app.get("/")
def root():
    return {"message": "🚀 SkillPath API is live!", "docs": "/docs"}
