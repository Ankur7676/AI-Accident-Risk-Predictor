from fastapi import APIRouter
from Backend.api_services import get_route

router = APIRouter(prefix="/routes", tags=["Routing"])

@router.get("/")
def route(src: str, dst: str):
    s_lat, s_lng = map(float, src.split(","))
    d_lat, d_lng = map(float, dst.split(","))
    route_data = get_route((s_lat, s_lng), (d_lat, d_lng))
    return route_data
