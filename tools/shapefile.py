"""Reads the polygons of a zipped shapefile of the United States Census Bureau, with the fields of each one."""
import io
import struct
import zipfile
from pathlib import Path

POLYGON = 5


def _fields(dbf: bytes) -> list[dict[str, str]]:
    count, header, width = struct.unpack('<IHH', dbf[4:12])
    columns = []
    for at in range(32, header - 1, 32):
        columns.append((dbf[at : at + 11].split(b'\0')[0].decode('ascii'), dbf[at + 16]))
    rows = []
    for i in range(count):
        at = header + i * width + 1
        row = {}
        for name, size in columns:
            row[name] = dbf[at : at + size].decode('utf8').strip()
            at += size
        rows.append(row)
    return rows


def _shapes(shp: bytes) -> list[dict]:
    file = io.BytesIO(shp)
    file.seek(100)
    shapes = []
    while head := file.read(8):
        record = file.read(struct.unpack('>II', head)[1] * 2)
        if struct.unpack('<I', record[:4])[0] != POLYGON:
            raise ValueError('The file holds a shape that is not a polygon')
        parts, points = struct.unpack('<II', record[36:44])
        starts = [*struct.unpack(f'<{parts}I', record[44 : 44 + 4 * parts]), points]
        flat = struct.unpack(f'<{2 * points}d', record[44 + 4 * parts : 44 + 4 * parts + 16 * points])
        pairs = list(zip(flat[::2], flat[1::2]))
        shapes.append({'type': 'Polygon', 'coordinates': [pairs[a:b] for a, b in zip(starts, starts[1:])]})
    return shapes


def read(path: Path) -> list[tuple[dict[str, str], dict]]:
    """The fields and the geometry of every shape in the file."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        shp = archive.read(next(name for name in names if name.endswith('.shp')))
        dbf = archive.read(next(name for name in names if name.endswith('.dbf')))
    return list(zip(_fields(dbf), _shapes(shp), strict=True))
