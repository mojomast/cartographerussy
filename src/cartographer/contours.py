from typing import List, Tuple

CONTOUR_TABLE = {
    1: [(0.5, 1, 0, 0.5)],
    2: [(1, 0.5, 0.5, 1)],
    3: [(0.5, 1, 1, 0.5)],
    4: [(1, 0.5, 0.5, 0)],
    5: [(0.5, 0, 0, 0.5), (1, 0.5, 0.5, 1)],
    6: [(0.5, 0, 0.5, 1)],
    7: [(0.5, 0, 0, 0.5)],
    8: [(0, 0.5, 0.5, 0)],
    9: [(0, 0.5, 0.5, 1)],
    10: [(0, 0.5, 0.5, 0), (1, 0.5, 0.5, 1)],
    11: [(1, 0.5, 0.5, 0)],
    12: [(0, 0.5, 1, 0.5)],
    13: [(1, 0.5, 0.5, 1)],
    14: [(0.5, 1, 1, 0.5)],
}


def trace_contours(grid: List[List[float]], threshold: float) -> List[Tuple[float, float, float, float]]:
    """Trace isohypses for a single threshold using marching squares."""
    h = len(grid)
    w = len(grid[0])
    segments: List[Tuple[float, float, float, float]] = []
    for y in range(h - 1):
        for x in range(w - 1):
            case = (
                (grid[y][x] >= threshold) << 3
                | (grid[y][x + 1] >= threshold) << 2
                | (grid[y + 1][x + 1] >= threshold) << 1
                | (grid[y + 1][x] >= threshold)
            )
            for seg in CONTOUR_TABLE.get(case, []):
                segments.append((x + seg[0], y + seg[1], x + seg[2], y + seg[3]))
    return segments
