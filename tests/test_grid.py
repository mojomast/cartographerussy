import csv
from pathlib import Path

import pytest

from cartographer.grid import load_grid


class TestLoadGrid:
    def test_load_grid_basic(self, tmp_path: Path):
        path = tmp_path / "level.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["x", "y", "tile_type", "difficulty", "spawn_flag"])
            writer.writeheader()
            writer.writerow({"x": 1, "y": 2, "tile_type": "a", "difficulty": 5.0, "spawn_flag": 1})
            writer.writerow({"x": 3, "y": 4, "tile_type": "b", "difficulty": 3.0, "spawn_flag": 0})
        grid, spawn = load_grid(path, 8, 8)
        assert grid[2][1] == 5.0
        assert grid[4][3] == 3.0
        assert spawn == (1, 2)

    def test_load_grid_default_spawn(self, tmp_path: Path):
        path = tmp_path / "level.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["x", "y", "tile_type", "difficulty", "spawn_flag"])
            writer.writeheader()
            writer.writerow({"x": 0, "y": 0, "tile_type": "a", "difficulty": 1.0, "spawn_flag": 0})
        grid, spawn = load_grid(path, 4, 4)
        assert spawn == (2, 2)

    def test_load_grid_missing_difficulty(self, tmp_path: Path):
        path = tmp_path / "level.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["x", "y", "tile_type", "difficulty", "spawn_flag"])
            writer.writeheader()
            writer.writerow({"x": 0, "y": 0, "tile_type": "a", "difficulty": "", "spawn_flag": 0})
        grid, spawn = load_grid(path, 2, 2)
        assert grid[0][0] == 0.0

    def test_load_grid_out_of_bounds_ignored(self, tmp_path: Path):
        path = tmp_path / "level.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["x", "y", "tile_type", "difficulty", "spawn_flag"])
            writer.writeheader()
            writer.writerow({"x": 10, "y": 0, "tile_type": "a", "difficulty": 9.0, "spawn_flag": 0})
        grid, _ = load_grid(path, 4, 4)
        assert all(grid[y][x] == 0.0 for y in range(4) for x in range(4))

    def test_load_grid_extra_columns_ok(self, tmp_path: Path):
        path = tmp_path / "level.csv"
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["x", "y", "tile_type", "difficulty", "spawn_flag", "extra"])
            writer.writeheader()
            writer.writerow({"x": 0, "y": 0, "tile_type": "a", "difficulty": 7.0, "spawn_flag": 1, "extra": "foo"})
        grid, spawn = load_grid(path, 2, 2)
        assert grid[0][0] == 7.0
        assert spawn == (0, 0)
