from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ── Request ──────────────────────────────────────────────────────────────────
class GenerateRequest(BaseModel):
    goal: str = Field(..., min_length=2, max_length=500)
    current_role: Optional[str] = Field(None, max_length=255)
    current_skills: Optional[str] = Field(None, max_length=1000)
    timeframe: Optional[str] = Field(None, max_length=100)
    focus_area: Optional[str] = Field(None, max_length=2000)


# ── Roadmap data shapes ───────────────────────────────────────────────────────
class Phase(BaseModel):
    phase: str
    duration: Optional[str] = None
    goal: Optional[str] = None
    milestones: list[str] = []
    resources: list[str] = []


class RoadmapData(BaseModel):
    title: str
    summary: str
    totalDuration: Optional[str] = None
    phases: list[Phase] = []


# ── Responses ─────────────────────────────────────────────────────────────────
class GenerateResponse(BaseModel):
    slug: str
    roadmap_data: RoadmapData
    created_at: Optional[datetime] = None


class RoadmapListItem(BaseModel):
    id: int
    slug: str
    goal: str
    timeframe: Optional[str]
    phases_count: int
    created_at: datetime


class RoadmapDetail(BaseModel):
    id: int
    slug: str
    goal: str
    current_role: Optional[str]
    current_skills: Optional[str]
    timeframe: Optional[str]
    focus_area: Optional[str]
    roadmap_data: RoadmapData
    created_at: datetime
