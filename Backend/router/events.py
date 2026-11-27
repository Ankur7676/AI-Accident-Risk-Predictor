from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import os, psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta

router = APIRouter(prefix="/events", tags=["events"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class EventReq(BaseModel):
    lat: float
    lng: float
    radius_m: int = 2000
    window_hours: int = 24

class EventResp(BaseModel):
    impact_score: float
    events: List[dict]

@router.post("/risk-impact", response_model=EventResp)
def events_risk(req: EventReq):
    """Aggregate events (festivals, roadworks) that increase near-term risk from events_risk_data table."""
    try:
        conn = get_conn()
        cur = conn.cursor()
        sql = """
        SELECT name, start_time, end_time, severity
        FROM events_risk_data
        WHERE ( (lat - %s)^2 + (lng - %s)^2 ) <= (%s/111000.0)^2
        AND (start_time <= now() + interval '%s hour' AND end_time >= now())
        """
        cur.execute(sql, (req.lat, req.lng, req.radius_m, req.window_hours))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not rows:
        return {"impact_score": 0.0, "events": []}

    # Simple aggregation
    total_sev = sum((r['severity'] or 1) for r in rows)
    impact = min(100.0, total_sev * 10.0)
    events = [{"name": r.get('name'), "start_time": r.get('start_time'), "end_time": r.get('end_time'), "severity": r.get('severity')} for r in rows]
    return {"impact_score": round(impact,2), "events": events}
