import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List


@dataclass
class QuadrantReport:
    quadrant: str
    cell_count: int
    total_difficulty: float
    max_distance: float
    mean_distance: float
    density: float = field(init=False)

    def __post_init__(self):
        self.density = self.total_difficulty / self.cell_count if self.cell_count > 0 else 0.0


@dataclass
class AuditResult:
    projection: str
    reports: Dict[str, QuadrantReport]
    flags: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def _sector_8(dx: float, dy: float) -> str:
    angle = math.atan2(dy, dx)
    if -math.pi / 8 <= angle < math.pi / 8:
        return "E"
    elif math.pi / 8 <= angle < 3 * math.pi / 8:
        return "NE"
    elif 3 * math.pi / 8 <= angle < 5 * math.pi / 8:
        return "N"
    elif 5 * math.pi / 8 <= angle < 7 * math.pi / 8:
        return "NW"
    elif angle >= 7 * math.pi / 8 or angle < -7 * math.pi / 8:
        return "W"
    elif -7 * math.pi / 8 <= angle < -5 * math.pi / 8:
        return "SW"
    elif -5 * math.pi / 8 <= angle < -3 * math.pi / 8:
        return "S"
    else:
        return "SE"


def _quadrant(dx: float, dy: float) -> str:
    if dx >= 0 and dy >= 0:
        return "NE"
    elif dx < 0 and dy >= 0:
        return "NW"
    elif dx < 0 and dy < 0:
        return "SW"
    else:
        return "SE"


def audit_azimuthal(grid, spawn) -> AuditResult:
    """Directional bias audit using 8 sectors."""
    sx, sy = spawn
    h = len(grid)
    w = len(grid[0])
    sectors: Dict[str, List[Tuple[float, float]]] = {
        "E": [], "NE": [], "N": [], "NW": [],
        "W": [], "SW": [], "S": [], "SE": [],
    }
    for y in range(h):
        for x in range(w):
            dx = x - sx
            dy = y - sy
            if dx == 0 and dy == 0:
                continue
            s = _sector_8(dx, dy)
            d = math.hypot(dx, dy)
            sectors[s].append((d, grid[y][x]))

    reports: Dict[str, QuadrantReport] = {}
    max_dists = []
    for s, vals in sectors.items():
        count = len(vals)
        total_diff = sum(v[1] for v in vals)
        max_d = max((v[0] for v in vals), default=0.0)
        mean_d = sum(v[0] for v in vals) / count if count else 0.0
        reports[s] = QuadrantReport(s, count, total_diff, max_d, mean_d)
        max_dists.append(max_d)

    flags: List[str] = []
    if max_dists:
        avg_max = sum(max_dists) / len(max_dists)
        for s, rep in reports.items():
            if avg_max > 0 and rep.max_distance < avg_max * 0.5:
                flags.append(f"sparse_sector:{s}")
            if rep.cell_count == 0:
                flags.append(f"empty_sector:{s}")

    return AuditResult("azimuthal", reports, flags)


def audit_equal_area(grid, spawn) -> AuditResult:
    """Fairness audit using 4 quadrants."""
    sx, sy = spawn
    h = len(grid)
    w = len(grid[0])
    quadrants: Dict[str, List[Tuple[float, float]]] = {
        "NE": [], "NW": [], "SE": [], "SW": [],
    }
    for y in range(h):
        for x in range(w):
            dx = x - sx
            dy = y - sy
            if dx == 0 and dy == 0:
                continue
            q = _quadrant(dx, dy)
            d = math.hypot(dx, dy)
            quadrants[q].append((d, grid[y][x]))

    reports: Dict[str, QuadrantReport] = {}
    total_hard = 0.0
    hard_by_quad: Dict[str, float] = {}
    for q, vals in quadrants.items():
        count = len(vals)
        total_diff = sum(v[1] for v in vals)
        max_d = max((v[0] for v in vals), default=0.0)
        mean_d = sum(v[0] for v in vals) / count if count else 0.0
        reports[q] = QuadrantReport(q, count, total_diff, max_d, mean_d)
        hard_by_quad[q] = total_diff
        total_hard += total_diff

    flags: List[str] = []
    if total_hard > 0:
        for q, diff in hard_by_quad.items():
            if diff / total_hard > 0.6:
                flags.append(f"lopsided_quadrant:{q}")

    return AuditResult("equal-area", reports, flags)
