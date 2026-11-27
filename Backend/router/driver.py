from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
import os, psycopg2
from psycopg2.extras import RealDictCursor
import math

router = APIRouter(prefix="/driver", tags=["driver"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class FatigueReq(BaseModel):
    trip_km: float
    start_hour: int
    driver_profile_id: Optional[int] = None
    weather_score: Optional[float] = 0.0
    road_score: Optional[float] = 0.0

class FatigueResp(BaseModel):
    fatigue_score: float
    recommendation: str
    details: Dict

@router.post("/fatigue-score", response_model=FatigueResp)
def fatigue_score(req: FatigueReq):
    """Estimate driver fatigue score using simple formula and optional driver_profile data."""
    base = min(req.trip_km / 100.0 * 30.0, 100.0)
    time_factor = 1.0
    if req.start_hour < 6 or req.start_hour > 22:
        time_factor = 1.2
    weather_factor = 1.0 + (req.weather_score / 100.0) * 0.5
    road_factor = 1.0 + (req.road_score / 100.0) * 0.4

    # Optionally fetch driver profile (if provided)
    personality_factor = 1.0
    if req.driver_profile_id:
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT experience_years, fatigue_level FROM driver_profile WHERE id = %s LIMIT 1", (req.driver_profile_id,))
            r = cur.fetchone()
            cur.close(); conn.close()
            if r:
                exp = r.get('experience_years') or 0
                fl = r.get('fatigue_level') or 1.0
                personality_factor = max(0.8, 1.0 - exp * 0.02) * fl
        except Exception:
            personality_factor = 1.0

    fatigue = base * time_factor * weather_factor * road_factor * personality_factor
    fatigue = min(max(fatigue, 0.0), 100.0)
    rec = "Take breaks every 2 hours" if fatigue > 60 else "Drive carefully and take short breaks"
    return {"fatigue_score": round(fatigue,2), "recommendation": rec, "details": {"base": base}}
