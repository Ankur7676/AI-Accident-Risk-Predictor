from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict
import os, datetime
import psycopg2
from psycopg2.extras import RealDictCursor

router = APIRouter(prefix="/weather", tags=["weather"])

# Try to import get_conn from project db helper, else fallback
try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class HazardRequest(BaseModel):
    lat: float
    lng: float
    radius_m: int = Field(2000, gt=0)

class ScoreResponse(BaseModel):
    score: float
    level: int
    details: Dict

@router.post("/hazard-score", response_model=ScoreResponse)
def hazard_score(req: HazardRequest):
    """Compute weather hazard score from weather_risk_data table (last 2 hours)."""
    try:
        conn = get_conn()
        cur = conn.cursor()
        sql = """
        SELECT rain_mm, visibility_m, wind_speed_mps, severity, timestamp
        FROM weather_risk_data
        WHERE ( (lat - %s)^2 + (lng - %s)^2 ) <= (%s/111000.0)^2
        AND timestamp > now() - interval '2 hour'
        ORDER BY timestamp DESC
        LIMIT 200;
        """
        cur.execute(sql, (req.lat, req.lng, req.radius_m))
        rows = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not rows:
        # No local DB data — return safe default and note missing data
        return {"score": 0.0, "level": 1, "details": {"message": "No recent weather data in DB"}}

    # Compute averages (safe handling of None)
    rain = sum((r['rain_mm'] or 0.0) for r in rows) / len(rows)
    vis = sum((r['visibility_m'] or 10000.0) for r in rows) / len(rows)
    wind = sum((r['wind_speed_mps'] or 0.0) for r in rows) / len(rows)
    sev = sum((r['severity'] or 0) for r in rows) / len(rows)

    # Normalize components
    rain_norm = min(rain / 50.0, 1.0)
    vis_norm = min(max((10000.0 - vis) / 10000.0, 0.0), 1.0)  # lower visibility -> higher norm
    wind_norm = min(wind / 30.0, 1.0)
    sev_norm = min(sev / 10.0, 1.0)

    score = 100.0 * (0.45 * rain_norm + 0.25 * vis_norm + 0.2 * wind_norm + 0.1 * sev_norm)
    level = 3 if score > 70 else 2 if score > 40 else 1
    details = {
        "avg_rain_mm": round(rain, 3),
        "avg_visibility_m": round(vis, 1),
        "avg_wind_mps": round(wind, 2),
        "db_rows": len(rows),
    }
    return {"score": round(score, 2), "level": level, "details": details}
