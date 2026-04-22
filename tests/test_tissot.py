import math

import pytest

from cartographer.tissot import Ellipse, tissot_ellipse


class TestEllipse:
    def test_ratio_computed(self):
        e = Ellipse(0, 0, 6.0, 3.0, 0.0)
        assert e.ratio == pytest.approx(2.0)

    def test_ratio_zero_minor(self):
        e = Ellipse(0, 0, 5.0, 0.0, 0.0)
        assert e.ratio == pytest.approx(1.0)

    def test_post_init_default(self):
        # ratio is init=False and computed in __post_init__
        e = Ellipse(x=1, y=2, semi_major=4.0, semi_minor=2.0, orientation=0.5)
        assert e.ratio == pytest.approx(2.0)


class TestTissotEllipse:
    def test_left_to_right_orientation(self):
        # 8x8 grid where difficulty = x
        grid = [[float(x) for x in range(8)] for _ in range(8)]
        e = tissot_ellipse(grid, 4, 4, radius=2)
        # orientation should be near 0 (eastward)
        assert abs(e.orientation) < math.pi / 8

    def test_radial_gradient_circular(self):
        # 16x16 radial gradient centered at (8,8)
        grid = [[math.hypot(x - 8, y - 8) for x in range(16)] for y in range(16)]
        e = tissot_ellipse(grid, 8, 8, radius=2)
        # near center the gradient is roughly symmetric, ratio should be low
        assert e.ratio < 1.5

    def test_radius_parameter(self):
        grid = [[float(x) for x in range(8)] for _ in range(8)]
        e1 = tissot_ellipse(grid, 4, 4, radius=1)
        e2 = tissot_ellipse(grid, 4, 4, radius=3)
        assert e1.semi_minor == pytest.approx(1.0)
        assert e2.semi_minor == pytest.approx(3.0)

    def test_edge_clamping(self):
        grid = [[float(x) for x in range(8)] for _ in range(8)]
        e = tissot_ellipse(grid, 0, 0, radius=3)
        # Should not raise; samples clamped to grid bounds
        assert isinstance(e, Ellipse)

    def test_uniform_grid_circle(self):
        grid = [[5.0 for _ in range(8)] for _ in range(8)]
        e = tissot_ellipse(grid, 4, 4, radius=2)
        # Uniform difficulty => ratio == 1.0
        assert e.ratio == pytest.approx(1.0)
        assert e.semi_major == pytest.approx(e.semi_minor)
