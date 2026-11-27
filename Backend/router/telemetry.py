from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import os, psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

router = APIRouter(prefix="/telemetry", tags=["telemetry"])

try:
    from db import get_conn
except Exception:
    def get_conn():
        DATABASE_URL = os.getenv("DATABASE_URL")
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL not set")
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

class TelemetryPoint(BaseModel):
    vehicle_id: str
    timestamp: datetime
    lat: float
    lng: float
    speed_kmph: Optional[float] = None
    rpm: Optional[int] = None
    throttle: Optional[float] = None
    brake: Optional[bool] = None
    engine_temp: Optional[float] = None

class UploadResp(BaseModel):
    inserted: int
    summary: Dict

@router.post("/upload", response_model=UploadResp)
def upload(batch: List[TelemetryPoint]):
    """Insert batch telemetry points and return a small summary (harsh braking, overspeed events)."""
    if not batch:
        raise HTTPException(status_code=400, detail="Empty batch")

    try:
        conn = get_conn()
        cur = conn.cursor()
        args = []
        for p in batch:
            args.append((
                p.vehicle_id, p.timestamp, p.lat, p.lng,
                p.speed_kmph, p.rpm, p.throttle, p.brake, p.engine_temp
            ))
        insert_sql = """
        INSERT INTO telemetry_logs (vehicle_id, timestamp, lat, lng, speed_kmph, rpm, throttle, brake, engine_temp)
        VALUES %s
        """
        # Use psycopg2 mogrify style to build the values list
        values_str = ",".join(cur.mogrify("(%s,%s,%s,%s,%s,%s,%s,%s,%s)", tup).decode("utf-8") for tup in args)
        cur.execute("BEGIN;")
        cur.execute("INSERT INTO telemetry_logs (vehicle_id, timestamp, lat, lng, speed_kmph, rpm, throttle, brake, engine_temp) VALUES " + values_str)
        cur.execute("COMMIT;")
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Simple event detection
    harsh_brakes = 0
    overspeed = 0
    for i in range(1, len(batch)):
        prev = batch[i-1]
        curp = batch[i]
        if prev.vehicle_id == curp.vehicle_id and prev.speed_kmph and curp.speed_kmph:
            if prev.speed_kmph - curp.speed_kmph > 20:  # drop >20 kmph considered harsh
                harsh_brakes += 1
            if curp.speed_kmph and curp.speed_kmph > 120:
                overspeed += 1
    summary = {"harsh_brakes": harsh_brakes, "overspeed_events": overspeed}
    return {"inserted": len(batch), "summary": summary}
