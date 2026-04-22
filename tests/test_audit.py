import math

import pytest

from cartographer.audit import QuadrantReport, audit_azimuthal, audit_equal_area


class TestQuadrantReport:
    def test_density_computed(self):
        r = QuadrantReport("NE", 10, 50.0, 5.0, 2.5)
        assert r.density == pytest.approx(5.0)

    def test_density_zero_cells(self):
        r = QuadrantReport("NE", 0, 0.0, 0.0, 0.0)
        assert r.density == pytest.approx(0.0)


class TestAuditAzimuthal:
    def test_sectors_present(self):
        grid = [[float(x) for x in range(8)] for _ in range(8)]
        result = audit_azimuthal(grid, (4, 4))
        for s in ["E", "NE", "N", "NW", "W", "SW", "S", "SE"]:
            assert s in result.reports

    def test_empty_sector_flag(self):
        # 2x2 grid with spawn at (1,1); only SW cell has data -> many empty sectors
        grid = [[1.0, 0.0], [0.0, 0.0]]
        result = audit_azimuthal(grid, (1, 1))
        assert any("empty_sector" in f for f in result.flags)

    def test_no_flags_for_symmetric(self):
        grid = [[1.0 for _ in range(8)] for _ in range(8)]
        result = audit_azimuthal(grid, (4, 4))
        # Symmetric grid should have no empty sectors; may still have sparse flags if max distances vary
        assert not any("empty_sector" in f for f in result.flags)

    def test_timestamp_present(self):
        grid = [[0.0 for _ in range(4)] for _ in range(4)]
        result = audit_azimuthal(grid, (2, 2))
        assert result.timestamp


class TestAuditEqualArea:
    def test_quadrants_present(self):
        grid = [[float(x) for x in range(8)] for _ in range(8)]
        result = audit_equal_area(grid, (4, 4))
        for q in ["NE", "NW", "SE", "SW"]:
            assert q in result.reports

    def test_lopsided_flag(self):
        # Dump all high difficulty into NE
        grid = [[0.0 for _ in range(8)] for _ in range(8)]
        for y in range(4, 8):
            for x in range(4, 8):
                grid[y][x] = 100.0
        result = audit_equal_area(grid, (4, 4))
        assert any("lopsided_quadrant:NE" in f for f in result.flags)

    def test_balanced_no_lopsided(self):
        grid = [[1.0 for _ in range(8)] for _ in range(8)]
        result = audit_equal_area(grid, (4, 4))
        assert not any("lopsided" in f for f in result.flags)

    def test_cell_counts_sum(self):
        grid = [[float(x + y) for x in range(6)] for y in range(6)]
        result = audit_equal_area(grid, (3, 3))
        total = sum(r.cell_count for r in result.reports.values())
        # spawn cell excluded
        assert total == 35
