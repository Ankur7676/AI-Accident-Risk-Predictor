from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import math

router = APIRouter(prefix="/emergency", tags=["emergency"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def haversine_km_latlng(lat1, lng1, lat2, lng2):
    R = 6371.0
    import math
    a1, b1, a2, b2 = map(math.radians, (lat1, lng1, lat2, lng2))
    dlat = a2 - a1; dlon = b2 - b1
    return 2*R*math.asin(math.sqrt(math.sin(dlat/2)**2 + math.cos(a1)*math.cos(a2)*math.sin(dlon/2)**2))

class ETAResp(BaseModel):
    eta_minutes: float
    confidence: float
    details: Dict

@router.get("/response-time", response_model=ETAResp)
def response_time(lat: float = Query(...), lng: float = Query(...), max_radius_m: int = 5000):
    """Return predicted ambulance arrival time using nearest emergency_response_data rows"""
    try:
        conn = get_conn()
        cur = conn.cursor()
        sql = """
        SELECT lat, lng, avg_response_minutes, samples
        FROM emergency_response_data
        ORDER BY ( (lat - %s)^2 + (lng - %s)^2 )
        LIMIT 10;
        """
        cur.execute(sql, (lat, lng))
        rows = cur.fetchall()
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if not rows:
        raise HTTPException(status_code=404, detail="No emergency response data available")

    # Weighted average by inverse distance
    weights = []
    etas = []
    for r in rows:
        d_km = haversine_km_latlng(lat, lng, r['lat'], r['lng'])
        w = 1.0 / (max(0.1, d_km) + 0.0001)
        weights.append(w)
        etas.append(r['avg_response_minutes'] or 30.0)
    total_w = sum(weights)
    weighted_eta = sum(e*w for e,w in zip(etas, weights)) / total_w
    # Basic adjustments: multiply by 1.1 for nighttime or heavy traffic could be applied later
    adjusted = weighted_eta
    confidence = min(0.95, 0.3 + 0.7 * (len(rows) / 10.0))
    return {"eta_minutes": round(adjusted,1), "confidence": round(confidence,2),
            "details": {"n_samples": len(rows)}}
