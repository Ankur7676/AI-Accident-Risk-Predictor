import requests
import openrouteservice as ors
from geopy.geocoders import Nominatim
import streamlit as st

# API Keys from secrets
ORS_API_KEY = st.secrets["ORS_API_KEY"]
TOMTOM_API_KEY = st.secrets["TOMTOM_API_KEY"]

# Initialize ORS client and geolocator
ors_client = ors.Client(key=ORS_API_KEY)
geolocator = Nominatim(user_agent="accident_app")

def geocode_address(address):
    """Geocode address to latitude & longitude."""
    loc = geolocator.geocode(address)
    if loc:
        return loc.latitude, loc.longitude
    return None, None

def get_route(start_coords, end_coords):
    """Fetch route between two coordinates using ORS API."""
    try:
        route = ors_client.directions(
            coordinates=[start_coords, end_coords],
            profile='driving-car',
            format='geojson'
        )
        if "features" in route and len(route["features"]) > 0:
            return route
        else:
            st.error("No route found for the given coordinates.")
            return None
    except Exception as e:
        st.error(f"Error fetching route: {e}")
        return None

def fetch_real_time_accidents(bbox):
    """Fetch real-time accident data from TomTom API."""
    url = f"https://api.tomtom.com/traffic/services/4/incidentDetails/s3/{bbox}/10/json?key={TOMTOM_API_KEY}"
    try:
        res = requests.get(url)
        if res.status_code == 200:
            return res.json().get('incidents', [])
        else:
            st.error(f"TomTom API error: {res.status_code}")
            return []
    except Exception as e:
        st.error(f"Error fetching real-time accidents: {e}")
        return []
