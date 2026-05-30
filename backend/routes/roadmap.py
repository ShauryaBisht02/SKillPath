from fastapi import APIRouter, HTTPException, Query
from slugify import slugify
from datetime import datetime
import google.generativeai as genai
import json, re, os
from dotenv import load_dotenv

from backend.database import get_db
from backend.models import (
    GenerateRequest, GenerateResponse,
    RoadmapData, RoadmapListItem, RoadmapDetail,
)

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))
_model = genai.GenerativeModel("gemini-2.5-flash")

router = APIRouter(prefix="/api/roadmaps", tags=["Roadmaps"])


# ── Gemini helper ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a world-class career coach AI. Generate a detailed, realistic career roadmap.

Return ONLY a valid JSON object — no markdown, no explanation — with this exact structure:
{
  "title": "string",
  "summary": "string (2-3 sentences)",
  "totalDuration": "string",
  "phases": [
    {
      "phase": "string (phase name)",
      "duration": "string (e.g. Month 1-2)",
      "goal": "string (one-line phase goal)",
      "milestones": ["string", "string"],
      "resources": ["string (real course/book/tool)"]
    }
  ]
}
Rules: 4-6 phases, 4-7 milestones each, 2-4 real resources each. Be specific and actionable."""


def _call_gemini(req: GenerateRequest) -> RoadmapData:
    prompt = f"""You are a career coach AI. Generate a career roadmap as valid JSON only.

IMPORTANT: Return ONLY raw JSON. No markdown. No backticks. No explanation. Just the JSON object.

{{
  "title": "roadmap title here",
  "summary": "2-3 sentence summary here",
  "totalDuration": "X months",
  "phases": [
    {{
      "phase": "Phase Name",
      "duration": "Month 1-2",
      "goal": "one line goal",
      "milestones": ["milestone 1", "milestone 2", "milestone 3"],
      "resources": ["resource 1", "resource 2"]
    }}
  ]
}}

Goal: {req.goal}
Current Role: {req.current_role or 'Not specified'}
Current Skills: {req.current_skills or 'Not specified'}
Timeframe: {req.timeframe or 'Flexible'}
Focus: {req.focus_area or 'None'}

Remember: RAW JSON ONLY. 4-6 phases. No markdown fences."""

    response = _model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            temperature=0.5,
            max_output_tokens=3000,
        ),
    )

    raw = response.text.strip()
    raw = re.sub(r"^```(?:json)?", "", raw).strip()
    raw = re.sub(r"```$", "", raw).strip()
    # Fix common JSON issues
    raw = raw[raw.find("{"):raw.rfind("}")+1]

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"Gemini returned invalid JSON: {e}")

    return RoadmapData(**data)


def _make_slug(goal: str) -> str:
    return f"{slugify(goal)}-{datetime.now().strftime('%Y%m%d%H%M%S')}"


# ── POST /api/roadmaps/generate ───────────────────────────────────────────────
@router.post("/generate", response_model=GenerateResponse, status_code=201)
def generate_roadmap(req: GenerateRequest):
    """Generate AI roadmap via Gemini and save to MySQL."""
    try:
        roadmap_data = _call_gemini(req)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini error: {e}")

    slug = _make_slug(req.goal)

    with get_db() as (conn, cursor):
        cursor.execute(
            """INSERT INTO roadmaps
               (slug, goal, current_role, current_skills, timeframe, focus_area, roadmap_data)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (
                slug, req.goal, req.current_role, req.current_skills,
                req.timeframe, req.focus_area,
                roadmap_data.model_dump_json(),
            ),
        )
        cursor.execute("SELECT created_at FROM roadmaps WHERE id = LAST_INSERT_ID()")
        row = cursor.fetchone()

    return GenerateResponse(
        slug=slug,
        roadmap_data=roadmap_data,
        created_at=row["created_at"] if row else None,
    )


# ── GET /api/roadmaps/ ────────────────────────────────────────────────────────
@router.get("/", response_model=list[RoadmapListItem])
def list_roadmaps(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """List all saved roadmaps, newest first."""
    with get_db() as (conn, cursor):
        cursor.execute(
            "SELECT id, slug, goal, timeframe, roadmap_data, created_at "
            "FROM roadmaps ORDER BY created_at DESC LIMIT %s OFFSET %s",
            (limit, offset),
        )
        rows = cursor.fetchall()

    items = []
    for row in rows:
        data = json.loads(row["roadmap_data"]) if isinstance(row["roadmap_data"], str) else row["roadmap_data"]
        items.append(RoadmapListItem(
            id=row["id"],
            slug=row["slug"],
            goal=row["goal"],
            timeframe=row["timeframe"],
            phases_count=len(data.get("phases", [])),
            created_at=row["created_at"],
        ))
    return items


# ── GET /api/roadmaps/{slug} ──────────────────────────────────────────────────
@router.get("/{slug}", response_model=RoadmapDetail)
def get_roadmap(slug: str):
    """Get one roadmap by slug and log a view."""
    with get_db() as (conn, cursor):
        cursor.execute("SELECT * FROM roadmaps WHERE slug = %s", (slug,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Roadmap not found")
        cursor.execute("INSERT INTO roadmap_views (roadmap_id) VALUES (%s)", (row["id"],))

    data = json.loads(row["roadmap_data"]) if isinstance(row["roadmap_data"], str) else row["roadmap_data"]
    return RoadmapDetail(
        id=row["id"],
        slug=row["slug"],
        goal=row["goal"],
        current_role=row["current_role"],
        current_skills=row["current_skills"],
        timeframe=row["timeframe"],
        focus_area=row["focus_area"],
        roadmap_data=RoadmapData(**data),
        created_at=row["created_at"],
    )


# ── DELETE /api/roadmaps/{slug} ───────────────────────────────────────────────
@router.delete("/{slug}", status_code=204)
def delete_roadmap(slug: str):
    """Delete a roadmap by slug."""
    with get_db() as (conn, cursor):
        cursor.execute("DELETE FROM roadmaps WHERE slug = %s", (slug,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Roadmap not found")


# ── GET /api/roadmaps/health ──────────────────────────────────────────────────
@router.get("/health/check")
def health():
    """DB ping health check."""
    try:
        with get_db() as (conn, cursor):
            cursor.execute("SELECT 1")
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB error: {e}")
