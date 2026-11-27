from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

_geolocator = Nominatim(user_agent='accident-risk-app')
_geocode = RateLimiter(_geolocator.geocode, min_delay_seconds=1)

def geocode_address(address):
    loc = _geocode(address)
    if not loc:
        return None
    return loc.latitude, loc.longitude