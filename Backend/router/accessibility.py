from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
import os, json

router = APIRouter(prefix="/accessibility", tags=["accessibility"])

# Simple palettes included; you can expand or load from DB
PALETTES = {
    "default": {"bg": "#ffffff", "primary": "#667eea", "accent": "#00b09b"},
    "protanopia": {"bg": "#ffffff", "primary": "#0072B2", "accent": "#D55E00"},
    "deuteranopia": {"bg": "#ffffff", "primary": "#56B4E9", "accent": "#E69F00"},
    "tritanopia": {"bg": "#ffffff", "primary": "#009E73", "accent": "#CC79A7"},
    "night": {"bg": "#0b1a2b", "primary": "#7aa2ff", "accent": "#ffcc66"},
    "high-contrast": {"bg": "#000000", "primary": "#ffff00", "accent": "#00ff00"}
}

class StyleResp(BaseModel):
    mode: str
    palette: Dict

@router.get("/style", response_model=StyleResp)
def get_style(mode: Optional[str] = "default"):
    p = PALETTES.get(mode, PALETTES["default"])
    return {"mode": mode, "palette": p}
