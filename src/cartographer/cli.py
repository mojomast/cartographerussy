import argparse
import csv
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

from .grid import load_grid
from .projections import (
    azimuthal_equal_area,
    azimuthal_equidistant,
    mercator_project,
    rasterize_projected,
)
from .tissot import tissot_ellipse
from .contours import trace_contours
from .audit import audit_azimuthal, audit_equal_area
from .triangulation import circumcircle, delaunay, triangle_min_angle
from .utils import (
    ascii_audit_report,
    ascii_heatmap,
    ascii_table_for_tissot,
    contours_to_svg,
)


def parse_spawn(s: str) -> Tuple[int, int]:
    parts = s.split(",")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Spawn must be formatted as x,y")
    return int(parts[0].strip()), int(parts[1].strip())


def parse_grid(s: str) -> Tuple[int, int]:
    parts = s.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("Grid must be formatted as WxH")
    return int(parts[0].strip()), int(parts[1].strip())


def cmd_load(args: argparse.Namespace) -> None:
    width, height = parse_grid(args.grid)
    grid, spawn = load_grid(args.file, width, height)
    flat = [v for row in grid for v in row]
    summary = {
        "width": width,
        "height": height,
        "spawn": list(spawn),
        "min_difficulty": min(flat) if flat else 0.0,
        "max_difficulty": max(flat) if flat else 0.0,
        "mean_difficulty": sum(flat) / len(flat) if flat else 0.0,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(summary, indent=2))


def cmd_project(args: argparse.Namespace) -> None:
    width, height = parse_grid(args.grid)
    grid, spawn_csv = load_grid(args.file, width, height)
    spawn = args.spawn

    if args.mode == "mercator":
        out_grid = mercator_project(grid, spawn)
    elif args.mode == "azimuthal":
        points = [(float(x), float(y), grid[y][x]) for y in range(height) for x in range(width)]
        projected = azimuthal_equidistant(points, spawn)
        out_grid = rasterize_projected(projected, width, height)
    elif args.mode == "equal-area":
        points = [(float(x), float(y), grid[y][x]) for y in range(height) for x in range(width)]
        projected = azimuthal_equal_area(points, spawn)
        out_grid = rasterize_projected(projected, width, height)
    else:
        raise ValueError(f"Unknown projection mode: {args.mode}")

    if args.output == "ascii":
        print(ascii_heatmap(out_grid))
    else:
        print(json.dumps(out_grid, indent=2))


def cmd_tissot(args: argparse.Namespace) -> None:
    width, height = parse_grid(args.grid)
    grid, _ = load_grid(args.file, width, height)
    ellipses = []
    spacing = args.spacing
    for y in range(0, height, spacing):
        for x in range(0, width, spacing):
            ellipses.append(tissot_ellipse(grid, x, y))
    if args.output == "ascii":
        print(ascii_table_for_tissot(ellipses))
    else:
        data = [
            {
                "x": e.x,
                "y": e.y,
                "semi_major": e.semi_major,
                "semi_minor": e.semi_minor,
                "orientation": e.orientation,
                "ratio": e.ratio,
            }
            for e in ellipses
        ]
        print(json.dumps(data, indent=2))


def cmd_contour(args: argparse.Namespace) -> None:
    width, height = parse_grid(args.grid)
    grid, _ = load_grid(args.file, width, height)
    flat = [v for row in grid for v in row]
    min_val = min(flat)
    max_val = max(flat)
    step = args.step
    thresholds = []
    t = min_val + step
    while t < max_val:
        thresholds.append(t)
        t += step

    results = []
    for thr in thresholds:
        segs = trace_contours(grid, thr)
        results.append({"threshold": thr, "segments": segs})

    if args.format == "json":
        print(json.dumps(results, indent=2))
    else:
        svg_data = contours_to_svg(
            [(r["threshold"], r["segments"]) for r in results], width, height
        )
        print(svg_data)


def cmd_audit(args: argparse.Namespace) -> None:
    width, height = parse_grid(args.grid)
    grid, spawn = load_grid(args.file, width, height)
    if args.projection == "azimuthal":
        result = audit_azimuthal(grid, spawn)
    else:
        result = audit_equal_area(grid, spawn)

    if getattr(args, "format", "json") == "ascii":
        print(ascii_audit_report(result))
    else:
        data = {
            "projection": result.projection,
            "timestamp": result.timestamp,
            "reports": {
                q: {
                    "quadrant": r.quadrant,
                    "cell_count": r.cell_count,
                    "total_difficulty": r.total_difficulty,
                    "max_distance": r.max_distance,
                    "mean_distance": r.mean_distance,
                    "density": r.density,
                }
                for q, r in result.reports.items()
            },
            "flags": result.flags,
        }
        print(json.dumps(data, indent=2))


def cmd_triangulate(args: argparse.Namespace) -> None:
    waypoints = []
    with args.waypoints.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                x = float(row["x"])
                y = float(row["y"])
            except (KeyError, ValueError):
                continue
            waypoints.append((x, y))

    tris = delaunay(waypoints)
    triangles_data = []
    bad_triangles = []
    for tri in tris:
        a = waypoints[tri[0]]
        b = waypoints[tri[1]]
        c = waypoints[tri[2]]
        min_a = triangle_min_angle(a, b, c)
        circ = circumcircle(a, b, c)
        tri_info = {
            "indices": list(tri),
            "vertices": [list(a), list(b), list(c)],
            "min_angle_deg": math.degrees(min_a),
            "circumcircle": list(circ) if circ else None,
        }
        triangles_data.append(tri_info)
        if math.degrees(min_a) < args.min_angle:
            bad_triangles.append(tri_info)

    overlaps = []
    for i in range(len(triangles_data)):
        c1 = triangles_data[i].get("circumcircle")
        if c1 is None:
            continue
        for j in range(i + 1, len(triangles_data)):
            c2 = triangles_data[j].get("circumcircle")
            if c2 is None:
                continue
            d = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
            if d < (c1[2] + c2[2]):
                overlaps.append((triangles_data[i]["indices"], triangles_data[j]["indices"]))

    result = {
        "waypoint_count": len(waypoints),
        "triangle_count": len(tris),
        "min_angle_threshold": args.min_angle,
        "bad_triangles": bad_triangles,
        "overlap_count": len(overlaps),
        "overlaps": overlaps,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(result, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Cartographer — map projection science for game levels"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_load = sub.add_parser("load")
    p_load.add_argument("file", type=Path)
    p_load.add_argument("--grid", required=True, help="WxH")

    p_proj = sub.add_parser("project")
    p_proj.add_argument("file", type=Path)
    p_proj.add_argument("--grid", required=True, help="WxH")
    p_proj.add_argument(
        "--mode", choices=["mercator", "azimuthal", "equal-area"], required=True
    )
    p_proj.add_argument("--spawn", required=True, type=parse_spawn)
    p_proj.add_argument("--output", choices=["ascii", "json"], default="ascii")

    p_tissot = sub.add_parser("tissot")
    p_tissot.add_argument("file", type=Path)
    p_tissot.add_argument("--grid", required=True, help="WxH")
    p_tissot.add_argument("--spacing", type=int, default=8)
    p_tissot.add_argument("--output", choices=["ascii", "json"], default="ascii")

    p_contour = sub.add_parser("contour")
    p_contour.add_argument("file", type=Path)
    p_contour.add_argument("--grid", required=True, help="WxH")
    p_contour.add_argument("--step", type=float, default=0.5)
    p_contour.add_argument("--format", choices=["json", "svg"], default="json")

    p_audit = sub.add_parser("audit")
    p_audit.add_argument("file", type=Path)
    p_audit.add_argument("--grid", required=True, help="WxH")
    p_audit.add_argument(
        "--projection", choices=["azimuthal", "equal-area"], required=True
    )
    p_audit.add_argument("--format", choices=["ascii", "json"], default="json")

    p_tri = sub.add_parser("triangulate")
    p_tri.add_argument("--waypoints", type=Path, required=True)
    p_tri.add_argument("--min-angle", type=float, default=15.0)

    args = parser.parse_args()
    if args.cmd == "load":
        cmd_load(args)
    elif args.cmd == "project":
        cmd_project(args)
    elif args.cmd == "tissot":
        cmd_tissot(args)
    elif args.cmd == "contour":
        cmd_contour(args)
    elif args.cmd == "audit":
        cmd_audit(args)
    elif args.cmd == "triangulate":
        cmd_triangulate(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
