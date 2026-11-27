from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# FIXED import path
from router import (
    driver,
    events,
    weather,
    road,
    emergency,
    parking,
    breakpoints,
    hotspot,
    accessibility,
    telemetry
)

app = FastAPI(
    title="SafeRoute API",
    description="AI-powered backend for accident prediction, routing, safety, IoT, and environmental risk scoring.",
    version="1.0.0"
)

# ----------------------------
# CORS (REQUIRED for Streamlit)
# ----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow frontend (Streamlit)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# Register all routers
# ----------------------------
app.include_router(driver.router, prefix="/driver", tags=["Driver"])
app.include_router(events.router, prefix="/events", tags=["Events"])
app.include_router(weather.router, prefix="/weather", tags=["Weather"])
app.include_router(road.router, prefix="/road", tags=["Road Conditions"])
app.include_router(emergency.router, prefix="/emergency", tags=["Emergency"])
app.include_router(parking.router, prefix="/parking", tags=["Parking"])
app.include_router(breakpoints.router, prefix="/breakpoints", tags=["Fatigue Breakpoints"])
app.include_router(hotspot.router, prefix="/hotspot", tags=["Hotspot Predictions"])
app.include_router(accessibility.router, prefix="/accessibility", tags=["Accessibility"])
app.include_router(telemetry.router, prefix="/telemetry", tags=["Telemetry"])

# ----------------------------
# Health Check
# ----------------------------
@app.get("/")
def home():
    return {
        "status": "API running",
        "service": "SafeRoute Backend",
        "version": "1.0.0"
    }
