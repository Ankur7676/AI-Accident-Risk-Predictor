from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import os, math
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta

router = APIRouter(prefix="/accident", tags=["accident"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class BBoxReq(BaseModel):
    lat_min: float
    lng_min: float
    lat_max: float
    lng_max: float
    hours_ahead: Optional[int] = 24

class Hotspot(BaseModel):
    lat: float
    lng: float
    risk_score: float
    reason: Optional[str]

@router.post("/hotspot-predict", response_model=List[Hotspot])
def predict_hotspots(req: BBoxReq):
    """Return stored predictions from hotspot_predictions table inside bbox and time window."""
    try:
        conn = get_conn()
        cur = conn.cursor()
        end_time = datetime.utcnow() + timedelta(hours=req.hours_ahead)
        sql = """
        SELECT lat, lng, risk_score, reason
        FROM hotspot_predictions
        WHERE lat BETWEEN %s AND %s
          AND lng BETWEEN %s AND %s
          AND predicted_time <= %s
        ORDER BY risk_score DESC
        LIMIT 100;
        """
        cur.execute(sql, (req.lat_min, req.lat_max, req.lng_min, req.lng_max, end_time))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return [{"lat": r['lat'], "lng": r['lng'], "risk_score": float(r['risk_score']), "reason": r.get('reason')} for r in rows]
