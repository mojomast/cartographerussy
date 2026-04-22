import math

import pytest

from cartographer.contours import CONTOUR_TABLE, trace_contours


class TestTraceContours:
    def test_all_below_returns_empty(self):
        grid = [[0.0 for _ in range(4)] for _ in range(4)]
        segs = trace_contours(grid, 1.0)
        assert segs == []

    def test_all_above_returns_empty(self):
        grid = [[5.0 for _ in range(4)] for _ in range(4)]
        segs = trace_contours(grid, 1.0)
        assert segs == []

    def test_known_case(self):
        # Single high cell surrounded by low cells
        grid = [
            [0.0, 0.0, 0.0],
            [0.0, 5.0, 0.0],
            [0.0, 0.0, 0.0],
        ]
        segs = trace_contours(grid, 2.5)
        # Expect some segments forming a loop around the center cell
        assert len(segs) > 0

    def test_closed_loop_around_peak(self):
        # 32x32 Gaussian peak at center
        size = 32
        cx, cy = size / 2, size / 2
        grid = [[10.0 * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / 50) for x in range(size)] for y in range(size)]
        max_val = max(v for row in grid for v in row)
        # Pick threshold well below max but above edges
        segs_low = trace_contours(grid, max_val * 0.3)
        segs_high = trace_contours(grid, max_val * 0.7)
        # Lower threshold should produce more segments (larger loop)
        assert len(segs_low) >= len(segs_high)

    def test_monotonic_with_step(self):
        size = 16
        grid = [[float(x) for x in range(size)] for _ in range(size)]
        steps = [1.0, 0.5, 0.25]
        counts = []
        for step in steps:
            segs = []
            t = step
            while t < size - 1:
                segs.extend(trace_contours(grid, t))
                t += step
            counts.append(len(segs))
        # More thresholds -> more segments (monotonically non-decreasing)
        for i in range(len(counts) - 1):
            assert counts[i] <= counts[i + 1]

    def test_contour_table_coverage(self):
        # Ensure every key in table produces segments
        for case in CONTOUR_TABLE:
            # Minimal 2x2 grid for each case
            a = (case >> 3) & 1
            b = (case >> 2) & 1
            c = (case >> 1) & 1
            d = case & 1
            grid = [
                [float(a * 10), float(b * 10)],
                [float(d * 10), float(c * 10)],
            ]
            segs = trace_contours(grid, 5.0)
            assert len(segs) == len(CONTOUR_TABLE[case])
