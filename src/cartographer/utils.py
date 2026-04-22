from typing import List, Tuple

ASCII_RAMP = " .:-=+*#%@"


def ascii_heatmap(grid: List[List[float]]) -> str:
    """Render a grid as an ASCII heatmap."""
    if not grid:
        return ""
    h = len(grid)
    w = len(grid[0])
    flat = [grid[y][x] for y in range(h) for x in range(w)]
    minv = min(flat)
    maxv = max(flat)
    if maxv == minv:
        ramp_idx = lambda v: 0  # noqa: E731
    else:
        ramp_idx = lambda v: int((v - minv) / (maxv - minv) * (len(ASCII_RAMP) - 1))  # noqa: E731
    lines = []
    for y in range(h):
        line = ""
        for x in range(w):
            line += ASCII_RAMP[ramp_idx(grid[y][x])]
        lines.append(line)
    return "\n".join(lines)


def ascii_table_for_tissot(ellipses) -> str:
    """Render a list of Ellipse objects as a plain-text table."""
    lines = ["x    y    major  minor  orient  ratio"]
    for e in ellipses:
        lines.append(
            f"{e.x:<4} {e.y:<4} {e.semi_major:6.2f} {e.semi_minor:6.2f} "
            f"{e.orientation:6.2f} {e.ratio:6.2f}"
        )
    return "\n".join(lines)


def ascii_audit_report(result) -> str:
    """Render an AuditResult as plain text."""
    lines = [f"Audit projection: {result.projection}", "-" * 50]
    for q in sorted(result.reports.keys()):
        r = result.reports[q]
        lines.append(
            f"{q}: cells={r.cell_count}, total_diff={r.total_difficulty:.2f}, "
            f"max_d={r.max_distance:.2f}, mean_d={r.mean_distance:.2f}, "
            f"density={r.density:.2f}"
        )
    if result.flags:
        lines.append("Flags: " + ", ".join(result.flags))
    else:
        lines.append("Flags: none")
    return "\n".join(lines)


def contours_to_svg(
    segments_by_threshold: List[Tuple[float, List[tuple]]], width: int, height: int
) -> str:
    """Generate a minimal SVG from contour segments."""
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
    ]
    for _thr, segs in segments_by_threshold:
        for x1, y1, x2, y2 in segs:
            lines.append(
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="black" stroke-width="0.05"/>'
            )
    lines.append("</svg>")
    return "\n".join(lines)
