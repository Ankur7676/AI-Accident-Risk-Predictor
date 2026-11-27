import joblib
import os

BASE = os.path.join(os.path.dirname(__file__), "models")

def load_model(name):
    path = os.path.join(BASE, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Model not found: {path}")
    return joblib.load(path)

# Load all models
accident_model = load_model("accident_severity.pkl")
fatigue_model = load_model("fatigue_model.pkl")
event_model = load_model("event_risk.pkl")
road_quality_model = load_model("road_quality.pkl")
hotspot_model = load_model("hotspot_xgb.pkl")
emergency_model = load_model("emergency_xgb.pkl")
telemetry_model = load_model("telemetry.pkl")
breakpoints_model = load_model("breakpoints_model.pkl")
parking_safety_model = load_model("parking_safety_model.pkl")

# Weather model is rule-based
from models.weather_hazard import weather_score
