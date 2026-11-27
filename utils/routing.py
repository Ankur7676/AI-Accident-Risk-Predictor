import os
try:
    import openrouteservice as ors
except Exception:
    ors = None

OPENROUTE_KEY = os.getenv('OPENROUTE_KEY')

def fetch_routes(src_lat, src_lng, dst_lat, dst_lng, profile='driving-car'):
    if not OPENROUTE_KEY:
        raise RuntimeError('OPENROUTE_KEY not set')
    if ors is None:
        raise ImportError('openrouteservice package not installed')
    client = ors.Client(key=OPENROUTE_KEY)
    coords = [(src_lng, src_lat), (dst_lng, dst_lat)]
    routes = client.directions(coords, profile=profile, alternatives=3)
    # returns raw geojson-like structure
    return routes