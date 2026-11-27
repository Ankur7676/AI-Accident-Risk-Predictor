from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Dict
import os
import psycopg2
from psycopg2.extras import RealDictCursor

router = APIRouter(prefix="/parking", tags=["parking"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class ParkingSpot(BaseModel):
    id: int
    name: str
    lat: float
    lng: float
    safety_score: float
    occupancy_pct: float

@router.get("/safe-spots", response_model=List[ParkingSpot])
def safe_spots(lat: float = Query(...), lng: float = Query(...), radius_m: int = 2000, limit: int = 5):
    """Return top safe parking spots within radius (sorted by adjusted safety)"""
    try:
        conn = get_conn()
        cur = conn.cursor()
        sql = """
        SELECT id, name, lat, lng, safety_score, occupancy_pct, lighting_score, cctv
        FROM parking_safety_score
        ORDER BY ( (lat - %s)^2 + (lng - %s)^2 )
        LIMIT 200;
        """
        cur.execute(sql, (lat, lng))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not rows:
        return []

    def adjusted(r):
        base = r['safety_score'] or 0.0
        occ = r['occupancy_pct'] or 0.0
        return base * max(0.0, 1.0 - occ/100.0)

    scored = []
    for r in rows:
        scored.append({
            "id": r['id'],
            "name": r.get('name') or "parking",
            "lat": r['lat'],
            "lng": r['lng'],
            "safety_score": round(adjusted(r), 2),
            "occupancy_pct": r.get('occupancy_pct') or 0.0
        })
    topk = sorted(scored, key=lambda x: -x['safety_score'])[:limit]
    return topk
