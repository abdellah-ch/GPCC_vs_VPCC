"""Minimal, dependency-free PLY reader/writer (numpy only).

* Reads ascii, binary_little_endian and binary_big_endian.
* Properties are always accessed BY NAME: TMC13 writes decoded files with the
  colour order green, blue, red, so positional access would silently swap channels.
* Only the 'vertex' element is read. Other elements (faces) are ignored when
  they come after the vertex element; that holds for every dataset in this project.
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field

import numpy as np

_TYPES = {
    "char": "i1", "int8": "i1", "uchar": "u1", "uint8": "u1",
    "short": "i2", "int16": "i2", "ushort": "u2", "uint16": "u2",
    "int": "i4", "int32": "i4", "uint": "u4", "uint32": "u4",
    "float": "f4", "float32": "f4", "double": "f8", "float64": "f8",
}
_COLOR_ALIASES = {"red": ("red", "r"), "green": ("green", "g"), "blue": ("blue", "b")}


class PlyError(ValueError):
    pass


@dataclass
class PlyHeader:
    fmt: str
    elements: list[tuple[str, int, list[tuple[str, str]]]]   # (name, count, [(prop, type)])
    header_bytes: int
    comments: list[str] = field(default_factory=list)

    def element(self, name="vertex"):
        for e in self.elements:
            if e[0] == name:
                return e
        raise PlyError(f"no '{name}' element")

    @property
    def vertex_count(self) -> int:
        return self.element("vertex")[1]

    @property
    def vertex_props(self) -> list[str]:
        return [p for p, _ in self.element("vertex")[2]]


@dataclass
class PointCloud:
    xyz: np.ndarray                       # (N,3) float64
    rgb: np.ndarray | None = None         # (N,3) uint8 or None
    reflectance: np.ndarray | None = None  # (N,) or None
    normals: np.ndarray | None = None      # (N,3) or None

    def __len__(self):
        return len(self.xyz)


def read_header(path: str) -> PlyHeader:
    with open(path, "rb") as f:
        first = f.readline()
        if first.strip() != b"ply":
            raise PlyError(f"{path}: not a PLY file")
        fmt, elements, comments = None, [], []
        while True:
            raw = f.readline()
            if not raw:
                raise PlyError(f"{path}: unterminated header")
            line = raw.decode("ascii", "replace").strip()
            if not line:
                continue
            tok = line.split()
            if tok[0] == "format":
                fmt = tok[1]
            elif tok[0] in ("comment", "obj_info"):
                comments.append(line)
            elif tok[0] == "element":
                elements.append((tok[1], int(tok[2]), []))
            elif tok[0] == "property":
                if tok[1] == "list":
                    elements[-1][2].append((tok[4], "list:" + tok[2] + ":" + tok[3]))
                else:
                    if tok[1] not in _TYPES:
                        raise PlyError(f"{path}: unknown property type {tok[1]}")
                    elements[-1][2].append((tok[2], tok[1]))
            elif tok[0] == "end_header":
                return PlyHeader(fmt, elements, f.tell(), comments)


def count_points(path: str) -> int:
    return read_header(path).vertex_count


def _find(props: list[str], names) -> str | None:
    low = {p.lower(): p for p in props}
    for n in names:
        if n in low:
            return low[n]
    return None


def read_ply(path: str) -> PointCloud:
    h = read_header(path)
    name, n, props = h.element("vertex")
    if h.elements[0][0] != "vertex" and h.fmt != "ascii":
        raise PlyError(f"{path}: binary PLY with elements before 'vertex' is not supported")
    if any(t.startswith("list:") for _, t in props):
        raise PlyError(f"{path}: list properties in vertex element are not supported")
    if h.fmt == "ascii":
        with open(path, "rb") as f:
            f.seek(h.header_bytes)
            skip = 0
            for en, cnt, _ in h.elements:
                if en == "vertex":
                    break
                skip += cnt
            for _ in range(skip):
                f.readline()
            data = np.loadtxt(f, max_rows=n, ndmin=2) if n else np.zeros((0, len(props)))
        cols = {p: data[:, i] for i, (p, _) in enumerate(props)}
    elif h.fmt in ("binary_little_endian", "binary_big_endian"):
        end = "<" if h.fmt == "binary_little_endian" else ">"
        dt = np.dtype([(p, end + _TYPES[t]) for p, t in props])
        arr = np.fromfile(path, dtype=dt, count=n, offset=h.header_bytes)
        if len(arr) != n:
            raise PlyError(f"{path}: expected {n} vertices, got {len(arr)}")
        cols = {p: arr[p] for p, _ in props}
    else:
        raise PlyError(f"{path}: unsupported format {h.fmt}")
    pnames = [p for p, _ in props]
    xs = [_find(pnames, (c,)) for c in ("x", "y", "z")]
    if None in xs:
        raise PlyError(f"{path}: missing x/y/z")
    xyz = np.stack([np.asarray(cols[c], dtype=np.float64) for c in xs], axis=1)
    rgb = None
    cn = [_find(pnames, _COLOR_ALIASES[c]) for c in ("red", "green", "blue")]
    if None not in cn:
        rgb = np.stack([np.clip(np.rint(np.asarray(cols[c], dtype=np.float64)), 0, 255) for c in cn],
                       axis=1).astype(np.uint8)
    refl = None
    rn = _find(pnames, ("reflectance", "intensity", "refc"))
    if rn:
        refl = np.asarray(cols[rn])
    nn = [_find(pnames, (c,)) for c in ("nx", "ny", "nz")]
    normals = None
    if None not in nn:
        normals = np.stack([np.asarray(cols[c], dtype=np.float64) for c in nn], axis=1)
    return PointCloud(xyz, rgb, refl, normals)


def write_ply(path: str, pc: PointCloud, binary: bool = True, xyz_type: str = "float",
              write_normals: bool = False) -> None:
    """Write a PLY with properties x y z [nx ny nz] [red green blue] [reflectance] (in that order)."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    n = len(pc.xyz)
    fields = [("x", xyz_type), ("y", xyz_type), ("z", xyz_type)]
    if write_normals and pc.normals is not None:
        fields += [("nx", "float"), ("ny", "float"), ("nz", "float")]
    if pc.rgb is not None:
        fields += [("red", "uchar"), ("green", "uchar"), ("blue", "uchar")]
    if pc.reflectance is not None:
        fields += [("reflectance", "ushort")]
    head = ["ply", f"format {'binary_little_endian' if binary else 'ascii'} 1.0",
            "comment written by ecopcc", f"element vertex {n}"]
    head += [f"property {t} {nme}" for nme, t in fields]
    head += ["end_header"]
    cols = {"x": pc.xyz[:, 0], "y": pc.xyz[:, 1], "z": pc.xyz[:, 2]}
    if write_normals and pc.normals is not None:
        cols.update(nx=pc.normals[:, 0], ny=pc.normals[:, 1], nz=pc.normals[:, 2])
    if pc.rgb is not None:
        cols.update(red=pc.rgb[:, 0], green=pc.rgb[:, 1], blue=pc.rgb[:, 2])
    if pc.reflectance is not None:
        cols["reflectance"] = pc.reflectance
    with open(path, "wb") as f:
        f.write(("\n".join(head) + "\n").encode("ascii"))
        if binary:
            dt = np.dtype([(nme, "<" + _TYPES[t]) for nme, t in fields])
            arr = np.empty(n, dtype=dt)
            for nme, _ in fields:
                arr[nme] = cols[nme]
            arr.tofile(f)
        else:
            fmts = []
            for nme, t in fields:
                fmts.append("%d" if _TYPES[t][0] in "iu" else "%.6f")
            np.savetxt(f, np.stack([np.asarray(cols[nme], dtype=np.float64) for nme, _ in fields], axis=1),
                       fmt=fmts)


def sha256_file(path: str, block: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(block), b""):
            h.update(b)
    return h.hexdigest()


def canonical_digest(pc: PointCloud) -> str:
    """Order-independent digest of positions+colours (to compare clouds exactly)."""
    xyz = np.round(pc.xyz, 6)
    parts = [xyz]
    if pc.rgb is not None:
        parts.append(pc.rgb.astype(np.float64))
    m = np.concatenate(parts, axis=1)
    m = m[np.lexsort(m.T[::-1])]
    return hashlib.sha256(np.ascontiguousarray(m).tobytes()).hexdigest()
