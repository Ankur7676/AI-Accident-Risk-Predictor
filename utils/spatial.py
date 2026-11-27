import numpy as np
from scipy.spatial import cKDTree

class AccidentKDTree:
    def __init__(self, points):
        # points: list of (lat, lng, severity)
        self.coords = np.array([[p[0], p[1]] for p in points])
        self.severity = np.array([p[2] for p in points])
        if len(self.coords) > 0:
            self.tree = cKDTree(self.coords)
        else:
            self.tree = None

    def query_radius_count(self, lat, lng, radius_deg=0.001):
        # radius_deg ~= ~111km * deg; for small radius (0.001 ~ 111m) good enough approx
        if self.tree is None:
            return 0, 0
        idxs = self.tree.query_ball_point([lat, lng], radius_deg)
        if not idxs:
            return 0, 0
        count = len(idxs)
        severity_sum = self.severity[idxs].sum()
        return count, int(severity_sum)

    def risk_for_line(self, polyline_points, radius_deg=0.001):
        # polyline_points: list of (lat, lng) along route
        total_count = 0
        total_sev = 0
        for lat, lng in polyline_points:
            c, s = self.query_radius_count(lat, lng, radius_deg)
            total_count += c
            total_sev += s
        # risk: weighted severity per km (simple heuristic)
        risk_score = total_sev + 0.5 * total_count
        return risk_score