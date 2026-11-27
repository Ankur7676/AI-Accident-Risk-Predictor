# backend/models/weather_hazard.py

def weather_score(rain_mm, fog_density, wind_kmph):
    """
    Hybrid weather hazard engine.
    Output: risk score (0–100)
    """
    score = 0

    # Rain risk
    if rain_mm > 40:
        score += 50
    elif rain_mm > 20:
        score += 30

    # Fog risk
    if fog_density > 0.7:
        score += 40
    elif fog_density > 0.4:
        score += 20

    # Wind risk
    if wind_kmph > 60:
        score += 30
    elif wind_kmph > 40:
        score += 15

    return min(score, 100)
