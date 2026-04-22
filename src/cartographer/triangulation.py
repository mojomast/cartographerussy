import math
from typing import List, Optional, Tuple

Point = Tuple[float, float]


def circumcircle(a: Point, b: Point, c: Point) -> Optional[Tuple[float, float, float]]:
    """Return (cx, cy, radius) of the circumcircle of triangle abc, or None if collinear."""
    ax, ay = a
    bx, by = b
    cx_, cy_ = c
    d = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
    if d == 0:
        return None
    ux = (
        (ax * ax + ay * ay) * (by - cy_)
        + (bx * bx + by * by) * (cy_ - ay)
        + (cx_ * cx_ + cy_ * cy_) * (ay - by)
    ) / d
    uy = (
        (ax * ax + ay * ay) * (cx_ - bx)
        + (bx * bx + by * by) * (ax - cx_)
        + (cx_ * cx_ + cy_ * cy_) * (bx - ax)
    ) / d
    r = math.hypot(ux - ax, uy - ay)
    return (ux, uy, r)


def delaunay(points: List[Point]) -> List[Tuple[int, int, int]]:
    """Bowyer–Watson Delaunay triangulation. Returns list of triangle index tuples."""
    if len(points) < 3:
        return []

    minx = min(p[0] for p in points)
    maxx = max(p[0] for p in points)
    miny = min(p[1] for p in points)
    maxy = max(p[1] for p in points)
    dx = maxx - minx
    dy = maxy - miny
    dmax = max(dx, dy) * 2
    midx = (minx + maxx) / 2
    midy = (miny + maxy) / 2
    st = [
        (midx - 2 * dmax, midy - dmax),
        (midx + 2 * dmax, midy - dmax),
        (midx, midy + 2 * dmax),
    ]
    all_pts = points + st
    triangles: List[Tuple[Tuple[int, int, int], Optional[Tuple[float, float, float]]]] = [
        ((len(points), len(points) + 1, len(points) + 2), circumcircle(*st))
    ]

    for i, p in enumerate(points):
        bad: List[Tuple[Tuple[int, int, int], Optional[Tuple[float, float, float]]]] = []
        for tri, circ in triangles:
            if circ and math.hypot(p[0] - circ[0], p[1] - circ[1]) <= circ[2]:
                bad.append((tri, circ))
        boundary = []
        for tri, _ in bad:
            for edge in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                shared = any(
                    edge[0] in t2 and edge[1] in t2
                    for t2, _ in bad if t2 is not tri
                )
                if not shared:
                    boundary.append(edge)
        for item in bad:
            triangles.remove(item)
        for e in boundary:
            c = circumcircle(all_pts[e[0]], all_pts[e[1]], p)
            if c:
                triangles.append(((e[0], e[1], i), c))

    return [tri for tri, _ in triangles if all(v < len(points) for v in tri)]


def triangle_min_angle(a: Point, b: Point, c: Point) -> float:
    """Return the smallest interior angle of triangle abc in radians."""
    ab = math.hypot(a[0] - b[0], a[1] - b[1])
    bc = math.hypot(b[0] - c[0], b[1] - c[1])
    ca = math.hypot(c[0] - a[0], c[1] - a[1])
    if ab == 0 or bc == 0 or ca == 0:
        return 0.0
    # Law of cosines
    angle_a = math.acos((ab * ab + ca * ca - bc * bc) / (2 * ab * ca))
    angle_b = math.acos((ab * ab + bc * bc - ca * ca) / (2 * ab * bc))
    angle_c = math.pi - angle_a - angle_b
    return min(angle_a, angle_b, angle_c)


def circumcircles_overlap(
    c1: Optional[Tuple[float, float, float]], c2: Optional[Tuple[float, float, float]]
) -> bool:
    """Return True if two circumcircles overlap."""
    if c1 is None or c2 is None:
        return False
    d = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
    return d < (c1[2] + c2[2])
