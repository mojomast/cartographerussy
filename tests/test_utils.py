import pytest

from cartographer.audit import AuditResult, QuadrantReport, audit_equal_area
from cartographer.tissot import Ellipse
from cartographer.utils import (
    ascii_audit_report,
    ascii_heatmap,
    ascii_table_for_tissot,
    contours_to_svg,
)


class TestAsciiHeatmap:
    def test_empty(self):
        assert ascii_heatmap([]) == ""

    def test_uniform(self):
        grid = [[5.0 for _ in range(4)] for _ in range(4)]
        out = ascii_heatmap(grid)
        lines = out.split("\n")
        assert len(lines) == 4
        assert all(c == lines[0][0] for line in lines for c in line)

    def test_gradient(self):
        grid = [[float(x) for x in range(10)] for _ in range(2)]
        out = ascii_heatmap(grid)
        # First row should have increasing density
        assert len(out.split("\n")) == 2


class TestAsciiTableForTissot:
    def test_output(self):
        ellipses = [Ellipse(1, 2, 4.0, 2.0, 0.5)]
        out = ascii_table_for_tissot(ellipses)
        assert "1" in out
        assert "4.00" in out

    def test_empty(self):
        out = ascii_table_for_tissot([])
        assert "major" in out


class TestAsciiAuditReport:
    def test_output(self):
        grid = [[1.0 for _ in range(4)] for _ in range(4)]
        result = audit_equal_area(grid, (2, 2))
        out = ascii_audit_report(result)
        assert "equal-area" in out
        assert "NE" in out

    def test_flags_shown(self):
        # Lopsided grid
        grid = [[0.0 for _ in range(8)] for _ in range(8)]
        for y in range(4, 8):
            for x in range(4, 8):
                grid[y][x] = 100.0
        result = audit_equal_area(grid, (4, 4))
        out = ascii_audit_report(result)
        assert "lopsided" in out


class TestContoursToSvg:
    def test_basic(self):
        segs = [(1.0, [(0, 0, 1, 1)])]
        svg = contours_to_svg(segs, 4, 4)
        assert svg.startswith("<svg")
        assert "</svg>" in svg
        assert "line" in svg

    def test_empty(self):
        svg = contours_to_svg([], 4, 4)
        assert "<svg" in svg
        assert "line" not in svg
