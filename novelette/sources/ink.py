"""Expand the drawn centerlines into outlines using a pressure-sensitive round nib."""

from functools import lru_cache
from math import ceil, hypot
from re import findall

from shapely.affinity import affine_transform
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

SLANT = 0.25


def mix(a, b, t):
    return tuple(v + (w - v) * t for v, w in zip(a, b))


def cubic(a, b, c, d, t):
    return mix(mix(mix(a, b, t), mix(b, c, t), t),
               mix(mix(b, c, t), mix(c, d, t), t), t)


def paths(source):
    tokens = iter(findall(r"[MCL]|[-+]?(?:\d*\.)?\d+", source))
    points = []
    for command in tokens:
        if command == "M":
            if points:
                yield points
            points = [(float(next(tokens)), float(next(tokens)))]
        elif command == "C":
            a = points[-1]
            b, c, d = [(float(next(tokens)), float(next(tokens))) for _ in range(3)]
            length = sum(hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip((a, b, c), (b, c, d)))
            steps = max(4, ceil(length / 8))
            points.extend(cubic(a, b, c, d, i / steps) for i in range(1, steps + 1))
        elif command == "L":
            a, b = points[-1], (float(next(tokens)), float(next(tokens)))
            steps = max(2, ceil(hypot(b[0] - a[0], b[1] - a[1]) / 8))
            points.extend(mix(a, b, i / steps) for i in range(1, steps + 1))
        else:
            raise ValueError(f"Unexpected path token {command!r} in {source!r}")
    if points:
        yield points


def ink(points, pressure, taper, hairline):
    discs = []
    for i, (x, y) in enumerate(points):
        before = points[max(0, i - 1)]
        after = points[min(len(points) - 1, i + 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        down = max(0, -dy / max(1, hypot(dx, dy)))
        fullness = 0.88 + 0.12 * min(1, i / 7, (len(points) - 1 - i) / 7)
        # Upstrokes carry the point of the nib. Pressure builds only as the hand pulls down.
        radius = (9.15 if hairline else 8.45 + 13.65 * down ** 1.46) * pressure * fullness
        if taper:
            radius *= min(1, 0.32 + (len(points) - 1 - i) / 10, 0.54 + i / 7)
        discs.append(Point(x, y).buffer(radius, quad_segs=7))
    return unary_union([a.union(b).convex_hull for a, b in zip(discs, discs[1:])])


@lru_cache(maxsize=None)
def stroke(source, taper=False, hairline=False):
    pressure, path = (1.0, source) if source.startswith("M") else source.split(maxsplit=1)
    return unary_union([ink(points, float(pressure), taper, hairline) for points in paths(path) if len(points) > 1])


def transform(shape, scale_x=1, scale_y=1, dx=0, dy=0):
    return affine_transform(shape, (scale_x, 0, 0, scale_y, dx, dy))


def sheared(shape):
    return affine_transform(shape, (1, SLANT, 0, 1, 0, 0))


def draw(shape, pen):
    """Round the sampled contours with quadratic arcs and retain sharp ink intersections."""
    geometry = shape.simplify(0.65, preserve_topology=True)
    if geometry.is_empty:
        return
    polygons = (geometry,) if isinstance(geometry, Polygon) else geometry.geoms
    for polygon in polygons:
        polygon = orient(polygon, sign=-1)
        for ring in (polygon.exterior, *polygon.interiors):
            points = list(dict.fromkeys((round(x), round(y)) for x, y in ring.coords[:-1]))
            if len(points) < 3:
                continue
            pen.moveTo(mix(points[-1], points[0], 0.5))
            for i, point in enumerate(points):
                prev, following = points[i - 1], points[(i + 1) % len(points)]
                a = point[0] - prev[0], point[1] - prev[1]
                b = following[0] - point[0], following[1] - point[1]
                midpoint = mix(point, following, 0.5)
                if a[0] * b[0] + a[1] * b[1] < 0.6 * hypot(*a) * hypot(*b):
                    pen.lineTo(point)
                    pen.lineTo(midpoint)
                else:
                    pen.qCurveTo(point, midpoint)
            pen.closePath()
