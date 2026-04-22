import math
import random
import time
from pathlib import Path

import pytest

from cartographer.audit import audit_azimuthal, audit_equal_area
from cartographer.contours import trace_contours
from cartographer.projections import mercator_project
from cartographer.triangulation import delaunay
from cartographer.tissot import tissot_ellipse


class TestPerformance:
    def test_all_analyses_under_2_seconds(self):
        random.seed(42)
        size = 128
        grid = [
            [
                10.0 * math.exp(-((x - size / 2) ** 2 + (y - size / 2) ** 2) / 500)
                + random.uniform(-0.1, 0.1)
                for x in range(size)
            ]
            for y in range(size)
        ]
        spawn = (size // 2, size // 2)
        waypoints = [(random.uniform(0, size), random.uniform(0, size)) for _ in range(200)]

        start = time.perf_counter()

        # Mercator
        mercator_project(grid, spawn)

        # Tissot (full grid)
        for y in range(0, size, 4):
            for x in range(0, size, 4):
                tissot_ellipse(grid, x, y)

        # Contours (multiple thresholds)
        flat = [v for row in grid for v in row]
        min_val = min(flat)
        max_val = max(flat)
        step = 0.5
        t = min_val + step
        while t < max_val:
            trace_contours(grid, t)
            t += step

        # Audits
        audit_azimuthal(grid, spawn)
        audit_equal_area(grid, spawn)

        # Delaunay
        delaunay(waypoints)

        elapsed = time.perf_counter() - start
        assert elapsed < 2.0, f"Performance baseline exceeded: {elapsed:.2f}s"
