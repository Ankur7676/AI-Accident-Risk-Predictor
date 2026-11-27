from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import math

router = APIRouter(prefix="/road", tags=["road"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class Point(BaseModel):
    lat: float
    lng: float

class RouteScoreReq(BaseModel):
    start: Point
    end: Point
    sample_km: float = 10.0  # sample every N km

class ScoreResp(BaseModel):
    score: float
    level: int
    segments: List[Dict]

def haversine_km(a, b):
    R = 6371.0
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    return 2*R*math.asin(math.sqrt(math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2))

@router.post("/condition-score", response_model=ScoreResp)
def condition_score(req: RouteScoreReq):
    """Estimate road condition by sampling between start and end and querying road_quality_index"""
    try:
        dist_km = haversine_km((req.start.lat, req.start.lng), (req.end.lat, req.end.lng))
        if dist_km == 0:
            raise HTTPException(status_code=400, detail="Start and end are same")
        # Determine sample count
        n = max(1, int(max(1, dist_km // req.sample_km)))
        samples = []
        for i in range(n+1):
            frac = i / max(1, n)
            lat = req.start.lat + (req.end.lat - req.start.lat) * frac
            lng = req.start.lng + (req.end.lng - req.start.lng) * frac
            samples.append((lat, lng))

        conn = get_conn()
        cur = conn.cursor()
        seg_scores = []
        for lat, lng in samples:
            sql = """
            SELECT iri, pothole_count, construction, lane_width_m, severity
            FROM road_quality_index
            ORDER BY ( (lat - %s)^2 + (lng - %s)^2 )
            LIMIT 1
            """
            cur.execute(sql, (lat, lng))
            row = cur.fetchone()
            if row:
                iri = row['iri'] or 0.0
                poth = row['pothole_count'] or 0
                construction = 1.0 if row['construction'] else 0.0
                # normalize
                iri_norm = min(iri / 10.0, 1.0)
                poth_norm = min(poth / 20.0, 1.0)
                score = 100.0 * (0.55*iri_norm + 0.35*poth_norm + 0.10*construction)
            else:
                score = 10.0  # default low hazard
            seg_scores.append({"lat": lat, "lng": lng, "score": round(score,2)})
        cur.close(); conn.close()
        avg_score = sum(s['score'] for s in seg_scores) / len(seg_scores)
        level = 3 if avg_score > 70 else 2 if avg_score > 40 else 1
        return {"score": round(avg_score,2), "level": level, "segments": seg_scores}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
