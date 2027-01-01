"""Shapes for what is only seen, as (places, normals, places in the picture, faces). Taken from our Stardew Valley task."""

import functools
import math
from pathlib import Path

import numpy as np

FILES = Path(__file__).resolve().parent / "scenery"


# --- shapes as (places, normals, places in the picture, faces) --------------
@functools.cache
def scan(name):
    raw = (FILES / f"{name}.msh").read_bytes()
    a, b, c, f = np.frombuffer(raw, "<i4", 4)
    flat = np.frombuffer(raw, "<f4", 3 * a + 3 * b + 2 * c, 16)
    return flat[:3 * a].reshape(-1, 3), flat[3 * a:3 * (a + b)].reshape(-1, 3), flat[3 * (a + b):].reshape(-1, 2), np.frombuffer(raw, "<i4", 3 * f, 16 + 4 * len(flat)).reshape(-1, 3)


def scans(name):
    """All parts of a scan, in the order of their numbers."""
    return [scan(p.stem) for p in sorted(FILES.glob(f"{name}_[0-9]*.msh"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))]


def spin(x=0.0, y=0.0, z=0.0):
    (cx, sx), (cy, sy), (cz, sz) = ((math.cos(a), math.sin(a)) for a in (x, y, z))
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def put(part, pos, turn=np.eye(3), size=1.0):
    v, n, t, f = part
    return v * size @ turn.T + np.array(pos), n @ turn.T, t, f


def join(parts):
    at, out = 0, [[], [], [], []]
    for v, n, t, f in parts:
        for store, a in zip(out, (v, n, t, f + at)):
            store.append(a)
        at += len(v)
    return tuple(np.concatenate(a) for a in out)


def many(part, pos, angles, sizes):
    """One shape at many places at once."""
    v, n, t, f = part
    c, s = np.cos(angles)[:, None], np.sin(angles)[:, None]
    flat = lambda a: np.stack([c * a[:, 0] - s * a[:, 1], s * a[:, 0] + c * a[:, 1], np.broadcast_to(a[:, 2], (len(angles), len(a)))], 2)
    k = len(angles)
    return ((flat(v) * sizes[:, None, None] + pos[:, None]).reshape(-1, 3), flat(n).reshape(-1, 3), np.tile(t, (k, 1)),
            (f[None] + len(v) * np.arange(k)[:, None, None]).reshape(-1, 3))


def block(half, r=.004, scale=1.0, shift=(0, 0)):
    """A box with round edges. The grain of the picture runs along its longest side."""
    half, parts = np.array(half, float), []
    r = min(r, half.min() * .9)
    long = int(half.argmax())
    for axis in range(3):
        a, b = [k for k in range(3) if k != axis]
        if b == long:
            a, b = b, a
        steps = lambda h: np.concatenate([-h + r * np.array([0, .3, .6, 1]), h - r * np.array([1, .6, .3, 0])])
        u, w = np.meshgrid(steps(half[a]), steps(half[b]), indexing="ij")
        for side in (-1, 1):
            p = np.zeros((*u.shape, 3))
            p[..., axis], p[..., a], p[..., b] = side * half[axis], u, w
            inner = np.clip(p, -(half - r), half - r)
            n = (p - inner) / np.linalg.norm(p - inner, axis=2, keepdims=True)
            k = np.arange(u.size).reshape(u.shape)
            f = np.concatenate([np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:]], 2).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[:-1, 1:]], 2).reshape(-1, 3)])
            e = np.zeros(3); e[a] = 1; g = np.zeros(3); g[b] = 1
            if np.cross(e, g)[axis] * side < 0:
                f = f[:, ::-1]
            parts.append(((inner + r * n).reshape(-1, 3), n.reshape(-1, 3), np.stack([w, u], 2).reshape(-1, 2) * scale + np.array(shift), f))
    return join(parts)


def tube(line, radii, around=20, scale=1.0, closed=True):
    """A round pipe along a line, with a radius at each of its points."""
    line, radii = np.array(line, float), np.broadcast_to(np.array(radii, float), len(line))
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    side = np.cross(way[0], [0, 1, 0] if abs(way[0][1]) < .9 else [1, 0, 0])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    a = np.linspace(0, 2 * math.pi, around + 1)
    v, n, t = [], [], []
    for p, d, r, s in zip(line, way, radii, far):
        side = side - d * (side @ d); side /= np.linalg.norm(side)
        ring = np.cos(a)[:, None] * side + np.sin(a)[:, None] * np.cross(d, side)
        v.append(p + r * ring); n.append(ring); t.append(np.stack([a / (2 * math.pi) * max(radii.max() * 6.3 * scale, .01), np.full(len(a), s * scale)], 1))
    k = np.arange(len(line) * (around + 1)).reshape(len(line), -1)
    f = np.concatenate([np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:]], 2).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[1:, :-1]], 2).reshape(-1, 3)])
    parts = [(np.concatenate(v), np.concatenate(n), np.concatenate(t), f)]
    if closed:
        for end, sign in ((0, -1), (-1, 1)):
            ring = v[end][:-1]
            c = np.vstack([line[end], ring])
            k = np.arange(around)
            f = np.stack([np.zeros(around, int), 1 + k, 1 + (k + 1) % around], 1)
            parts.append((c, np.tile(way[end] * sign, (len(c), 1)), (c - line[end])[:, :2] * scale, f if sign > 0 else f[:, ::-1]))
    return join(parts)


def bend(points, steps=8):
    """A smooth line through points."""
    p = np.array(points, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for k in range(1, len(p) - 2):
        for s in np.linspace(0, 1, steps, endpoint=False):
            out.append(.5 * (2 * p[k] + (p[k + 1] - p[k - 1]) * s + (2 * p[k - 1] - 5 * p[k] + 4 * p[k + 1] - p[k + 2]) * s**2 + (3 * p[k] - p[k - 1] - 3 * p[k + 1] + p[k + 2]) * s**3))
    return np.array([*out, p[-2]])


def lathe(profile, around=40, scale=1.0):
    """A shape turned about the z axis from points (radius, height), with smooth sides."""
    p = np.array(profile, float)
    way = np.gradient(p, axis=0)
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    a = np.linspace(0, 2 * math.pi, around + 1)
    c, s = np.cos(a), np.sin(a)
    v = np.stack([p[:, :1] * c, p[:, :1] * s, np.broadcast_to(p[:, 1:], (len(p), len(a)))], 2)
    n = np.stack([out[:, :1] * c, out[:, :1] * s, np.broadcast_to(out[:, 1:], (len(p), len(a)))], 2)
    t = np.stack([np.broadcast_to(a * max(p[:, 0].max(), .01) * scale, (len(p), len(a))), np.broadcast_to(far[:, None] * scale, (len(p), len(a)))], 2)
    k = np.arange(v.shape[0] * v.shape[1]).reshape(v.shape[:2])
    f = np.concatenate([np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:]], 2).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, 1:], k[1:, :-1]], 2).reshape(-1, 3)])
    return v.reshape(-1, 3), n.reshape(-1, 3), t.reshape(-1, 2), f


def pack(part):
    v, n, t, f = part
    return np.array([len(v), len(n), len(t), len(f)], "<i4").tobytes() + b"".join(np.ascontiguousarray(a).astype(k).tobytes() for a, k in ((v, "<f4"), (n, "<f4"), (t, "<f4"), (f, "<i4")))
