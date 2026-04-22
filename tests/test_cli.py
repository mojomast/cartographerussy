import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(args, cwd=None):
    env = os.environ.copy()
    env["PYTHONPATH"] = SRC
    return subprocess.run(
        [sys.executable, "-m", "cartographer"] + args,
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd,
    )


class TestCliLoad:
    def test_load(self):
        result = run(["load", str(FIXTURES / "small.csv"), "--grid", "4x4"])
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["width"] == 4
        assert data["height"] == 4
        assert data["spawn"] == [1, 1]

    def test_load_missing_file(self):
        result = run(["load", "nonexistent.csv", "--grid", "4x4"])
        assert result.returncode != 0


class TestCliProject:
    def test_project_mercator_ascii(self):
        result = run(
            [
                "project",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--mode",
                "mercator",
                "--spawn",
                "1,1",
                "--output",
                "ascii",
            ]
        )
        assert result.returncode == 0
        assert result.stdout.strip()

    def test_project_mercator_json(self):
        result = run(
            [
                "project",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--mode",
                "mercator",
                "--spawn",
                "1,1",
                "--output",
                "json",
            ]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)
        assert len(data) == 4

    def test_project_azimuthal(self):
        result = run(
            [
                "project",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--mode",
                "azimuthal",
                "--spawn",
                "1,1",
                "--output",
                "json",
            ]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)

    def test_project_equal_area(self):
        result = run(
            [
                "project",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--mode",
                "equal-area",
                "--spawn",
                "1,1",
                "--output",
                "json",
            ]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)

    def test_project_invalid_spawn(self):
        result = run(
            [
                "project",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--mode",
                "mercator",
                "--spawn",
                "bad",
            ]
        )
        assert result.returncode != 0


class TestCliTissot:
    def test_tissot_ascii(self):
        result = run(
            ["tissot", str(FIXTURES / "linear.csv"), "--grid", "8x8", "--spacing", "4", "--output", "ascii"]
        )
        assert result.returncode == 0
        assert "major" in result.stdout

    def test_tissot_json(self):
        result = run(
            ["tissot", str(FIXTURES / "linear.csv"), "--grid", "8x8", "--spacing", "4", "--output", "json"]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)
        assert data[0]["ratio"] >= 1.0


class TestCliContour:
    def test_contour_json(self):
        result = run(
            ["contour", str(FIXTURES / "small.csv"), "--grid", "4x4", "--step", "1.0", "--format", "json"]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert isinstance(data, list)

    def test_contour_svg(self):
        result = run(
            ["contour", str(FIXTURES / "small.csv"), "--grid", "4x4", "--step", "1.0", "--format", "svg"]
        )
        assert result.returncode == 0
        assert result.stdout.startswith("<svg")


class TestCliAudit:
    def test_audit_azimuthal_json(self):
        result = run(
            ["audit", str(FIXTURES / "small.csv"), "--grid", "4x4", "--projection", "azimuthal"]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["projection"] == "azimuthal"
        assert "reports" in data

    def test_audit_equal_area_json(self):
        result = run(
            ["audit", str(FIXTURES / "small.csv"), "--grid", "4x4", "--projection", "equal-area"]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["projection"] == "equal-area"

    def test_audit_ascii(self):
        result = run(
            [
                "audit",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--projection",
                "equal-area",
                "--format",
                "ascii",
            ]
        )
        assert result.returncode == 0
        assert "Audit projection" in result.stdout


class TestCliTriangulate:
    def test_triangulate(self):
        result = run(
            ["triangulate", "--waypoints", str(FIXTURES / "enemies.csv"), "--min-angle", "15"]
        )
        assert result.returncode == 0
        data = json.loads(result.stdout)
        assert data["waypoint_count"] > 0
        assert "triangle_count" in data


class TestCliErrors:
    def test_invalid_grid_format(self):
        result = run(["load", str(FIXTURES / "small.csv"), "--grid", "bad"])
        assert result.returncode != 0

    def test_missing_required_grid(self):
        result = run(["project", str(FIXTURES / "small.csv"), "--mode", "mercator", "--spawn", "1,1"])
        assert result.returncode != 0
