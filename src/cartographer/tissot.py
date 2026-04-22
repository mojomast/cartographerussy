import math
from dataclasses import dataclass, field
from typing import List


@dataclass
class Ellipse:
    x: int
    y: int
    semi_major: float
    semi_minor: float
    orientation: float
    ratio: float = field(init=False)

    def __post_init__(self):
        self.ratio = self.semi_major / self.semi_minor if self.semi_minor > 0 else 1.0


def tissot_ellipse(grid: List[List[float]], x: int, y: int, radius: int = 3) -> Ellipse:
    """Compute a Tissot-inspired challenge ellipse at grid cell (x, y)."""
    h = len(grid)
    w = len(grid[0])
    samples = []
    for angle in (i * math.pi / 4 for i in range(8)):
        nx = max(0, min(w - 1, int(round(x + radius * math.cos(angle)))))
        ny = max(0, min(h - 1, int(round(y + radius * math.sin(angle)))))
        samples.append((angle, grid[ny][nx]))
    max_val = max(v for _, v in samples)
    min_val = min(v for _, v in samples)
    ratio = max_val / min_val if min_val > 0 else 1.0
    semi_major = radius * ratio
    semi_minor = float(radius)
    orientation = max(samples, key=lambda av: av[1])[0]
    return Ellipse(x, y, semi_major, semi_minor, orientation)
