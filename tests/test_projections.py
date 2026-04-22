import math
from typing import List, Tuple

import pytest

from cartographer.projections import (
    azimuthal_equal_area,
    azimuthal_equidistant,
    mercator_project,
    rasterize_projected,
)


class TestMercatorProject:
    def test_scale_at_spawn_is_one(self):
        grid = [[1.0 for _ in range(8)] for _ in range(8)]
        out = mercator_project(grid, (4, 4))
        assert out[4][4] == pytest.approx(1.0)

    def test_scale_increases_with_distance(self):
        grid = [[1.0 for _ in range(8)] for _ in range(8)]
        out = mercator_project(grid, (4, 4))
        d_center = out[4][4]
        d_far = out[0][0]
        assert d_far > d_center

    def test_dimensions_preserved(self):
        grid = [[float(x) for x in range(16)] for _ in range(12)]
        out = mercator_project(grid, (8, 6))
        assert len(out) == 12
        assert len(out[0]) == 16

    def test_zero_grid(self):
        grid = [[0.0 for _ in range(4)] for _ in range(4)]
        out = mercator_project(grid, (1, 1))
        assert all(v == 0.0 for row in out for v in row)


class TestAzimuthalEqualArea:
    def test_center_maps_to_zero(self):
        points = [(5.0, 5.0, 3.0)]
        proj = azimuthal_equal_area(points, (5.0, 5.0))
        assert proj[0][0] == pytest.approx(0.0)
        assert proj[0][1] == pytest.approx(0.0)
        assert proj[0][2] == pytest.approx(3.0)

    def test_quadrant_area_invariant(self):
        # Area invariant = cell count per quadrant is preserved.
        points = [
            (x, y, 1.0)
            for x in range(-2, 3)
            for y in range(-2, 3)
            if not (x == 0 and y == 0)
        ]
        raw_counts = {"NE": 0, "NW": 0, "SE": 0, "SW": 0}
        for x, y, _ in points:
            if x >= 0 and y >= 0:
                raw_counts["NE"] += 1
            elif x < 0 and y >= 0:
                raw_counts["NW"] += 1
            elif x < 0 and y < 0:
                raw_counts["SW"] += 1
            else:
                raw_counts["SE"] += 1
        proj = azimuthal_equal_area(points, (0.0, 0.0))
        proj_counts = {"NE": 0, "NW": 0, "SE": 0, "SW": 0}
        for px, py, _ in proj:
            if px >= 0 and py >= 0:
                proj_counts["NE"] += 1
            elif px < 0 and py >= 0:
                proj_counts["NW"] += 1
            elif px < 0 and py < 0:
                proj_counts["SW"] += 1
            else:
                proj_counts["SE"] += 1
        total_raw = sum(raw_counts.values())
        total_proj = sum(proj_counts.values())
        assert total_raw == total_proj
        for k in raw_counts:
            assert proj_counts[k] == raw_counts[k]

    def test_nonzero_point_moves(self):
        points = [(3.0, 0.0, 1.0)]
        proj = azimuthal_equal_area(points, (0.0, 0.0))
        assert proj[0][0] != 0.0 or proj[0][1] != 0.0


class TestAzimuthalEquidistant:
    def test_center_maps_to_zero(self):
        points = [(2.0, 2.0, 5.0)]
        proj = azimuthal_equidistant(points, (2.0, 2.0))
        assert proj[0][0] == pytest.approx(0.0)
        assert proj[0][1] == pytest.approx(0.0)

    def test_linear_scaling(self):
        points = [(4.0, 0.0, 1.0)]
        proj = azimuthal_equidistant(points, (0.0, 0.0), scale=2.0)
        assert proj[0][0] == pytest.approx(8.0)
        assert proj[0][1] == pytest.approx(0.0)


class TestRasterizeProjected:
    def test_empty(self):
        grid = rasterize_projected([], 4, 4)
        assert len(grid) == 4
        assert all(v == 0.0 for row in grid for v in row)

    def test_single_point(self):
        grid = rasterize_projected([(0.0, 0.0, 7.0)], 4, 4)
        assert grid[0][0] == pytest.approx(7.0)

    def test_multiple_points_average(self):
        # Two points map to same cell
        grid = rasterize_projected([(0.0, 0.0, 10.0), (0.0, 0.0, 20.0)], 2, 2)
        assert grid[0][0] == pytest.approx(15.0)

    def test_bounds_clamped(self):
        grid = rasterize_projected([(-100.0, -100.0, 3.0), (100.0, 100.0, 5.0)], 2, 2)
        assert grid[0][0] == pytest.approx(3.0)
        assert grid[1][1] == pytest.approx(5.0)
