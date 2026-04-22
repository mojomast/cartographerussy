import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run(args):
    env = os.environ.copy()
    env["PYTHONPATH"] = SRC
    return subprocess.run(
        [sys.executable, "-m", "cartographer"] + args,
        capture_output=True,
        text=True,
        env=env,
    )


class TestIntegration:
    def test_load_then_project_pipeline(self):
        # Load
        r1 = run(["load", str(FIXTURES / "level.csv"), "--grid", "16x16"])
        assert r1.returncode == 0
        meta = json.loads(r1.stdout)
        spawn = meta["spawn"]
        # Project
        r2 = run(
            [
                "project",
                str(FIXTURES / "level.csv"),
                "--grid",
                "16x16",
                "--mode",
                "mercator",
                "--spawn",
                f"{spawn[0]},{spawn[1]}",
                "--output",
                "json",
            ]
        )
        assert r2.returncode == 0
        proj = json.loads(r2.stdout)
        assert len(proj) == 16

    def test_tissot_then_contour_pipeline(self):
        r1 = run(
            [
                "tissot",
                str(FIXTURES / "level.csv"),
                "--grid",
                "16x16",
                "--spacing",
                "8",
                "--output",
                "json",
            ]
        )
        assert r1.returncode == 0
        ellipses = json.loads(r1.stdout)
        assert len(ellipses) > 0

        r2 = run(
            [
                "contour",
                str(FIXTURES / "level.csv"),
                "--grid",
                "16x16",
                "--step",
                "2.0",
                "--format",
                "json",
            ]
        )
        assert r2.returncode == 0
        contours = json.loads(r2.stdout)
        assert len(contours) > 0

    def test_audit_then_triangulate_pipeline(self):
        r1 = run(
            [
                "audit",
                str(FIXTURES / "level.csv"),
                "--grid",
                "16x16",
                "--projection",
                "equal-area",
            ]
        )
        assert r1.returncode == 0
        audit = json.loads(r1.stdout)
        assert "reports" in audit

        r2 = run(
            ["triangulate", "--waypoints", str(FIXTURES / "enemies.csv"), "--min-angle", "10"]
        )
        assert r2.returncode == 0
        tri = json.loads(r2.stdout)
        assert tri["waypoint_count"] == 20

    def test_full_ascii_pipeline(self):
        # Run all ascii outputs to ensure no crashes
        cmds = [
            ["load", str(FIXTURES / "small.csv"), "--grid", "4x4"],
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
            ],
            [
                "tissot",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--spacing",
                "2",
                "--output",
                "ascii",
            ],
            [
                "audit",
                str(FIXTURES / "small.csv"),
                "--grid",
                "4x4",
                "--projection",
                "azimuthal",
                "--format",
                "ascii",
            ],
        ]
        for c in cmds:
            result = run(c)
            assert result.returncode == 0, f"Command {c} failed: {result.stderr}"
