from fastapi import APIRouter
from Backend.api_services import geocode_address

router = APIRouter(prefix="/geocode", tags=["Geocoding"])

@router.get("/")
def geocode(address: str):
    lat, lng = geocode_address(address)
    if lat is None:
        return {"error": "Address not found"}
    return {"lat": lat, "lng": lng}
