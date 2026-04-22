import csv
from pathlib import Path
from typing import List, Tuple


def load_grid(path: Path, width: int, height: int) -> Tuple[List[List[float]], Tuple[int, int]]:
    """Load a level grid from a CSV file.

    Expected columns: x, y, tile_type, difficulty, spawn_flag
    """
    grid: List[List[float]] = [[0.0 for _ in range(width)] for _ in range(height)]
    spawn: List[Tuple[int, int]] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                x = int(row["x"])
                y = int(row["y"])
            except (KeyError, ValueError):
                continue
            if not (0 <= x < width and 0 <= y < height):
                continue
            try:
                grid[y][x] = float(row.get("difficulty", 0.0))
            except ValueError:
                grid[y][x] = 0.0
            if int(row.get("spawn_flag", 0)):
                spawn.append((x, y))
    if not spawn:
        spawn.append((width // 2, height // 2))
    return grid, spawn[0]
