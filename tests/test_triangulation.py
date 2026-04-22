import math

import pytest

from cartographer.triangulation import (
    circumcircle,
    circumcircles_overlap,
    delaunay,
    triangle_min_angle,
)


class TestCircumcircle:
    def test_equilateral(self):
        a = (0.0, 0.0)
        b = (2.0, 0.0)
        c = (1.0, math.sqrt(3))
        circ = circumcircle(a, b, c)
        assert circ is not None
        cx, cy, r = circ
        assert cx == pytest.approx(1.0, abs=1e-9)
        assert cy == pytest.approx(math.sqrt(3) / 3, abs=1e-9)
        assert r == pytest.approx(2 * math.sqrt(3) / 3, abs=1e-9)

    def test_collinear_returns_none(self):
        a = (0.0, 0.0)
        b = (1.0, 1.0)
        c = (2.0, 2.0)
        assert circumcircle(a, b, c) is None

    def test_right_triangle(self):
        a = (0.0, 0.0)
        b = (2.0, 0.0)
        c = (0.0, 2.0)
        circ = circumcircle(a, b, c)
        assert circ is not None
        cx, cy, r = circ
        assert cx == pytest.approx(1.0, abs=1e-9)
        assert cy == pytest.approx(1.0, abs=1e-9)
        assert r == pytest.approx(math.sqrt(2), abs=1e-9)


class TestTriangleMinAngle:
    def test_equilateral(self):
        a = (0.0, 0.0)
        b = (2.0, 0.0)
        c = (1.0, math.sqrt(3))
        assert triangle_min_angle(a, b, c) == pytest.approx(math.radians(60), abs=1e-9)

    def test_right_triangle(self):
        a = (0.0, 0.0)
        b = (3.0, 0.0)
        c = (0.0, 4.0)
        assert triangle_min_angle(a, b, c) == pytest.approx(math.radians(180 - 90 - 53.13), abs=1e-2)

    def test_degenerate(self):
        a = (0.0, 0.0)
        b = (0.0, 0.0)
        c = (1.0, 1.0)
        assert triangle_min_angle(a, b, c) == pytest.approx(0.0, abs=1e-9)


class TestDelaunay:
    def test_hexagonal_lattice_min_angle(self):
        # Regular hexagonal lattice points
        points = []
        for row in range(5):
            for col in range(5):
                x = col * 1.0 + (0.5 if row % 2 else 0.0)
                y = row * math.sqrt(3) / 2
                points.append((x, y))
        tris = delaunay(points)
        assert len(tris) > 0
        for tri in tris:
            a = points[tri[0]]
            b = points[tri[1]]
            c = points[tri[2]]
            ma = triangle_min_angle(a, b, c)
            assert math.degrees(ma) >= 30.0 - 1e-6

    def test_collinear_empty(self):
        points = [(float(i), float(i)) for i in range(10)]
        tris = delaunay(points)
        assert tris == []

    def test_random_no_crash(self):
        import random
        random.seed(0)
        points = [(random.random() * 100, random.random() * 100) for _ in range(50)]
        tris = delaunay(points)
        assert isinstance(tris, list)
        # All indices valid
        for tri in tris:
            assert all(0 <= idx < len(points) for idx in tri)
            assert len(set(tri)) == 3

    def test_duplicate_points(self):
        points = [(0.0, 0.0), (0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
        tris = delaunay(points)
        # Should not crash; may return some triangles
        assert isinstance(tris, list)

    def test_two_points_empty(self):
        points = [(0.0, 0.0), (1.0, 1.0)]
        assert delaunay(points) == []

    def test_three_points(self):
        points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
        tris = delaunay(points)
        assert len(tris) == 1
        assert sorted(tris[0]) == [0, 1, 2]


class TestCircumcirclesOverlap:
    def test_overlap_true(self):
        c1 = (0.0, 0.0, 2.0)
        c2 = (1.0, 0.0, 2.0)
        assert circumcircles_overlap(c1, c2) is True

    def test_overlap_false(self):
        c1 = (0.0, 0.0, 1.0)
        c2 = (3.0, 0.0, 1.0)
        assert circumcircles_overlap(c1, c2) is False

    def test_none_returns_false(self):
        assert circumcircles_overlap(None, (0.0, 0.0, 1.0)) is False
        assert circumcircles_overlap((0.0, 0.0, 1.0), None) is False
