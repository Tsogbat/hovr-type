"""Expand the drawn centerlines into outlines using a pressure-sensitive angled quill."""

from functools import lru_cache
from math import ceil, cos, hypot, pi, sin
from re import findall

from shapely.affinity import affine_transform
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import transform as map_coordinates
import numpy as np

SLANT = 1.005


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


# Elliptical quill cut on a diagonal. The middle of a pull spreads the tines.
NIB = [(cos(angle) + 0.20 * sin(angle), -0.34 * cos(angle) + 0.64 * sin(angle))
       for angle in (i * pi / 10 for i in range(20))]


def ink(points, pressure, taper, hairline):
    impressions = []
    last = len(points) - 1
    for i, (x, y) in enumerate(points):
        left, right = points[max(0, i - 1)], points[min(last, i + 1)]
        dx, dy = right[0] - left[0], right[1] - left[1]
        pull = max(0, (-dy + 0.19 * dx) / max(1, hypot(dx, dy)))
        radius = 9.8 if hairline else 10.2 + 23.4 * pull ** 1.75
        if last < 5 and not hairline:
            radius = 16.5
        elif taper:
            radius *= min(1, 0.23 + (last - i) / 16, 0.55 + i / 9)
        elif not hairline:
            radius *= min(1, 0.49 + (last - i) / 9, 0.54 + i / 8)
        radius *= pressure
        impressions.append(Polygon([(x + radius * u, y + radius * v) for u, v in NIB]))
    return unary_union([a.union(b).convex_hull for a, b in zip(impressions, impressions[1:])])


@lru_cache(maxsize=None)
def stroke(source, taper=False, hairline=False):
    pressure, path = (1.0, source) if source.startswith("M") else source.split(maxsplit=1)
    return unary_union([ink(points, float(pressure), taper, hairline) for points in paths(path) if len(points) > 1])


def transform(shape, scale_x=1, scale_y=1, dx=0, dy=0):
    return affine_transform(shape, (scale_x, 0, 0, scale_y, dx, dy))


def pen_height(y, lift, height, descent=1.50):
    # Separate the small writing zone from the long pen strokes on either
    # side. Smooth the transitions so the loops keep their continuous curves.
    rise = np.clip((y - 350) / 365, 0, 1)
    drop = np.clip(-y / 290, 0, 1)
    rise = rise * rise * (3 - 2 * rise)
    drop = drop * drop * (3 - 2 * drop)
    return y * (height + (1.13 - height) * rise + (descent - height) * drop) + lift


def hand(shape, slant, lift, height, descent=1.50):
    """Keep the bowl compact and let the upper loop open out above it."""
    def project(xy):
        x, y = xy[:, 0], xy[:, 1]
        y = pen_height(y, lift, height, descent)
        return np.column_stack((x + slant * (y - 116), y))
    return map_coordinates(shape, project)


def sheared(shape, slope=SLANT):
    return affine_transform(shape, (1, slope, 0, 1, 0, 0))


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
