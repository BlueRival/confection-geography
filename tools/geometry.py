"""Outlines that share their borders: neighbors keep the same border when it is simplified, and areas can be joined along it.

A ring is a closed list of points, first and last the same. A border is a line between two places where three or more areas or the sea meet, so it
belongs to one area or to two. Each border is simplified once, which leaves no gap and no overlap between neighbors.
"""
import math
from collections import Counter, defaultdict

Point = tuple[float, float]
Line = tuple[Point, ...]


def rings_of(geometry: dict) -> list[list[Point]]:
    """The rings of a GeoJSON polygon or multipolygon, holes included, without points that repeat."""
    parts = geometry['coordinates'] if geometry['type'] == 'MultiPolygon' else [geometry['coordinates']]
    rings = []
    for ring in (ring for part in parts for ring in part):
        points = [(round(p[0], 7), round(p[1], 7)) for p in ring]
        clean = [p for i, p in enumerate(points) if i == 0 or p != points[i - 1]]
        if len(clean) > 3:
            rings.append(clean)
    return rings


def area_of(ring: list[Point] | Line) -> float:
    """The area inside a ring in square degrees: above zero when the ring runs counterclockwise."""
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])) / 2


def box_of(points) -> tuple[float, float, float, float]:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _meeting_points(areas: dict[str, list[list[Point]]]) -> set[Point]:
    beside = defaultdict(set)
    for ring in (ring for rings in areas.values() for ring in rings):
        for before, point, after in zip([ring[-2], *ring[:-2]], ring[:-1], ring[1:]):
            beside[point].update((before, after))
    return {point for point, others in beside.items() if len(others) > 2}


def _one_way(line: list[Point]) -> Line:
    """The same line for both neighbors: from its smaller end, and a closed one from its smallest point."""
    if line[0] == line[-1]:
        start = line.index(min(line[:-1]))
        line = line[start:-1] + line[: start + 1]
        return tuple(line if line[1] < line[-2] else line[::-1])
    return tuple(line if line[0] < line[-1] else line[::-1])


def borders_of(areas: dict[str, list[list[Point]]]) -> dict[str, list[Line]]:
    """The borders of each area. A border between two areas is the same line in both."""
    meeting = _meeting_points(areas)
    borders = {}
    for name, rings in areas.items():
        borders[name] = []
        for ring in rings:
            first = next((i for i, p in enumerate(ring[:-1]) if p in meeting), 0)
            turned = ring[first:-1] + ring[: first + 1]
            cuts = [i for i, p in enumerate(turned) if p in meeting or i in (0, len(turned) - 1)]
            borders[name] += [_one_way(turned[a : b + 1]) for a, b in zip(cuts, cuts[1:])]
    return borders


def join(borders: list[Line]) -> list[Line]:
    """The outer borders of areas that become one: a border that two of them share falls away."""
    return [line for line, times in Counter(borders).items() if times % 2 == 1]


def _distance(p: Point, a: Point, b: Point) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = 0 if length == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def simplify(line: Line, tolerance: float) -> Line:
    """The line with fewer points, nowhere further from the first one than the tolerance (Douglas-Peucker)."""
    keep = {0, len(line) - 1}
    spans = [(0, len(line) - 1)]
    if line[0] == line[-1]:
        far = max(range(len(line)), key=lambda i: math.dist(line[0], line[i]))
        keep.add(far)
        spans = [(0, far), (far, len(line) - 1)]
    while spans:
        a, b = spans.pop()
        if b - a < 2:
            continue
        far, most = max(((i, _distance(line[i], line[a], line[b])) for i in range(a + 1, b)), key=lambda one: one[1])
        if most > tolerance:
            keep.add(far)
            spans += [(a, far), (far, b)]
    return tuple(line[i] for i in sorted(keep))


def rings_from(borders: list[Line]) -> list[Line]:
    """Puts borders together into closed rings."""
    rings = [line for line in borders if line[0] == line[-1]]
    open_lines = [line for line in borders if line[0] != line[-1]]
    at = defaultdict(list)
    for i, line in enumerate(open_lines):
        at[line[0]].append(i)
        at[line[-1]].append(i)
    left = set(range(len(open_lines)))
    while left:
        ring = list(open_lines[left.pop()])
        while ring[0] != ring[-1]:
            i = next((i for i in at[ring[-1]] if i in left), None)
            if i is None:
                break
            left.discard(i)
            line = open_lines[i]
            ring += line[1:] if line[0] == ring[-1] else line[-2::-1]
        if ring[0] == ring[-1]:
            rings.append(tuple(ring))
    return rings


def holds(ring: Line, point: Point) -> bool:
    """Whether a point is inside a ring."""
    x, y = point
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def _inner_point(ring: Line) -> Point:
    """A point inside a ring: in the middle of its widest part at the height halfway between two of its points."""
    ys = sorted({p[1] for p in ring})
    gap = max(range(len(ys) - 1), key=lambda i: ys[i + 1] - ys[i])
    y = (ys[gap] + ys[gap + 1]) / 2
    xs = sorted((x2 - x1) * (y - y1) / (y2 - y1) + x1 for (x1, y1), (x2, y2) in zip(ring, ring[1:]) if (y1 > y) != (y2 > y))
    a, b = max(zip(xs[::2], xs[1::2]), key=lambda pair: pair[1] - pair[0])
    return (a + b) / 2, y


def _polygons(rings: list[Line]) -> list[list[Line]]:
    """Sorts rings into outlines with their holes. An outline runs counterclockwise and a hole clockwise, as GeoJSON asks."""
    boxes = [box_of(ring) for ring in rings]
    sizes = [abs(area_of(ring)) for ring in rings]
    around = []
    for i, ring in enumerate(rings):
        x, y = _inner_point(ring)
        around.append([n for n, b in enumerate(boxes) if sizes[n] > sizes[i] and b[0] <= x <= b[2] and b[1] <= y <= b[3] and holds(rings[n], (x, y))])
    turned = [ring if (area_of(ring) > 0) == (len(around[i]) % 2 == 0) else ring[::-1] for i, ring in enumerate(rings)]
    outlines = {i: [turned[i]] for i in range(len(rings)) if len(around[i]) % 2 == 0}
    for i in range(len(rings)):
        if i not in outlines:
            smallest = min((n for n in around[i] if n in outlines), key=lambda n: sizes[n])
            outlines[smallest].append(turned[i])
    return sorted(outlines.values(), key=lambda polygon: -abs(area_of(polygon[0])))


def shape(borders: list[Line], tolerance: float) -> dict:
    """The GeoJSON of an area from its borders, simplified and rounded to what the tolerance can show. Islands too small to see are left out, but never all."""
    digits = max(1, math.ceil(-math.log10(tolerance)) + 1)

    def small(line: Line, by: float) -> Line:
        rounded = [(round(x, digits), round(y, digits)) for x, y in simplify(line, by)]
        return tuple(p for i, p in enumerate(rounded) if i == 0 or p != rounded[i - 1])

    def is_drawn(ring: Line) -> bool:
        return len(ring) > 3 and area_of(ring) != 0

    def is_seen(ring: Line) -> bool:
        x0, y0, x1, y1 = box_of(ring)
        return max(x1 - x0, y1 - y0) > 2 * tolerance

    rings = [ring for ring in rings_from([line for line in (small(b, tolerance) for b in borders) if len(line) > 1]) if is_drawn(ring)]
    kept = [ring for ring in rings if is_seen(ring)] or sorted(rings, key=lambda ring: -abs(area_of(ring)))[:1]
    if not kept:
        digits = 5
        kept = sorted(filter(is_drawn, rings_from([small(b, 0) for b in borders])), key=lambda ring: -abs(area_of(ring)))[:1]
    return {'type': 'MultiPolygon', 'coordinates': [[[list(p) for p in ring] for ring in polygon] for polygon in _polygons(kept)]}
