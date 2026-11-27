from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
import os, math
import psycopg2
from psycopg2.extras import RealDictCursor

router = APIRouter(prefix="/route", tags=["route"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class LatLng(BaseModel):
    lat: float
    lng: float

class BreakpointReq(BaseModel):
    start: LatLng
    end: LatLng
    prefer_rest_every_km: Optional[float] = 150.0   # user preference (km)

class Breakpoint(BaseModel):
    lat: float
    lng: float
    amenities: Optional[str]
    recommended_after_km: Optional[float]
    rest_quality_score: Optional[int]

def haversine_km(a, b):
    R = 6371.0
    import math
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    return 2*R*math.asin(math.sqrt(math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2))

@router.post("/breakpoints", response_model=List[Breakpoint])
def suggest_breakpoints(req: BreakpointReq):
    """Suggest rest breakpoints along route."""
    try:
        total_km = haversine_km((req.start.lat, req.start.lng), (req.end.lat, req.end.lng))
        if total_km < 10:
            return []

        # Suggest stops at multiples of prefer_rest_every_km
        num = max(1, int(total_km // req.prefer_rest_every_km))
        fractions = [(i+1) * req.prefer_rest_every_km / max(1, total_km) for i in range(num)]
        samples = []
        for frac in fractions:
            lat = req.start.lat + (req.end.lat - req.start.lat) * frac
            lng = req.start.lng + (req.end.lng - req.start.lng) * frac
            samples.append((lat, lng))

        conn = get_conn()
        cur = conn.cursor()
        results = []
        for lat, lng in samples:
            sql = """
            SELECT lat, lng, amenities, rest_quality_score, recommended_after_km
            FROM fatigue_breakpoint
            ORDER BY ( (lat - %s)^2 + (lng - %s)^2 )
            LIMIT 1;
            """
            cur.execute(sql, (lat, lng))
            r = cur.fetchone()
            if r:
                results.append({
                    "lat": r['lat'],
                    "lng": r['lng'],
                    "amenities": r.get('amenities'),
                    "recommended_after_km": r.get('recommended_after_km'),
                    "rest_quality_score": r.get('rest_quality_score')
                })
        cur.close(); conn.close()
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
