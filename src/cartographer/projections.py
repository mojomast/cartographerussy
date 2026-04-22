import math
from typing import List, Tuple


def mercator_project(grid: List[List[float]], spawn: Tuple[int, int]) -> List[List[float]]:
    """Apply a Mercator-inspired exponential scaling to the difficulty field."""
    h = len(grid)
    w = len(grid[0])
    sx, sy = spawn
    out: List[List[float]] = [[0.0 for _ in range(w)] for _ in range(h)]
    max_d = math.hypot(w, h)
    for y in range(h):
        for x in range(w):
            raw = grid[y][x]
            d = math.hypot(x - sx, y - sy)
            scale = math.cosh((d / max_d) * 2.0) if max_d > 0 else 1.0
            out[y][x] = raw * scale
    return out


def azimuthal_equal_area(
    points: List[Tuple[float, float, float]], center: Tuple[float, float], scale: float = 1.0
) -> List[Tuple[float, float, float]]:
    """Lambert azimuthal equal-area projection of points around a center."""
    cx, cy = center
    projected: List[Tuple[float, float, float]] = []
    for x, y, diff in points:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy)
        if d == 0:
            projected.append((0.0, 0.0, diff))
            continue
        k = math.sqrt(d) * scale / d
        projected.append((dx * k, dy * k, diff))
    return projected


def azimuthal_equidistant(
    points: List[Tuple[float, float, float]], center: Tuple[float, float], scale: float = 1.0
) -> List[Tuple[float, float, float]]:
    """Simple azimuthal projection preserving direction and distance ratio."""
    cx, cy = center
    projected: List[Tuple[float, float, float]] = []
    for x, y, diff in points:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy)
        if d == 0:
            projected.append((0.0, 0.0, diff))
            continue
        k = scale
        projected.append((dx * k, dy * k, diff))
    return projected


def rasterize_projected(
    projected: List[Tuple[float, float, float]], width: int, height: int
) -> List[List[float]]:
    """Rasterize a list of projected points onto a discrete grid."""
    if not projected:
        return [[0.0 for _ in range(width)] for _ in range(height)]
    min_px = min(p[0] for p in projected)
    max_px = max(p[0] for p in projected)
    min_py = min(p[1] for p in projected)
    max_py = max(p[1] for p in projected)
    range_x = max_px - min_px if max_px != min_px else 1.0
    range_y = max_py - min_py if max_py != min_py else 1.0

    accum: List[List[float]] = [[0.0 for _ in range(width)] for _ in range(height)]
    counts: List[List[int]] = [[0 for _ in range(width)] for _ in range(height)]

    for px, py, diff in projected:
        gx = int((px - min_px) / range_x * (width - 1))
        gy = int((py - min_py) / range_y * (height - 1))
        gx = max(0, min(width - 1, gx))
        gy = max(0, min(height - 1, gy))
        accum[gy][gx] += diff
        counts[gy][gx] += 1

    grid: List[List[float]] = [[0.0 for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if counts[y][x] > 0:
                grid[y][x] = accum[y][x] / counts[y][x]
    return grid
