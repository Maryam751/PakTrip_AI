"""
Geographic heuristic functions for A* Search.
Uses the Haversine formula to compute great-circle distance in kilometers.
"""

import math

EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great-circle distance (in km) between two points on Earth
    specified in decimal degrees using the Haversine formula.

    This serves as an admissible heuristic h(n) for A* Search on road graphs
    because straight-line surface distance is always less than or equal to
    actual road distance between two nodes (when graph weights >= straight-line km).
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2)
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return EARTH_RADIUS_KM * c
