"""Procedural 3D mesh generation, validation, AABB, and OBJ export."""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float


@dataclass
class Mesh:
    name: str
    vertices: list[Vec3] = field(default_factory=list)
    triangles: list[tuple[int, int, int]] = field(default_factory=list)

    def compute_aabb(self) -> tuple[Vec3, Vec3]:
        if not self.vertices:
            return Vec3(0, 0, 0), Vec3(0, 0, 0)
        xs = [v.x for v in self.vertices]
        ys = [v.y for v in self.vertices]
        zs = [v.z for v in self.vertices]
        return Vec3(min(xs), min(ys), min(zs)), Vec3(max(xs), max(ys), max(zs))

    def validate(self) -> list[str]:
        errors: list[str] = []
        n = len(self.vertices)
        for idx, v in enumerate(self.vertices):
            if any(math.isnan(c) or math.isinf(c) for c in (v.x, v.y, v.z)):
                errors.append(f"Vertex {idx} contains NaN or Inf")
        for t_idx, (a, b, c) in enumerate(self.triangles):
            if not (0 <= a < n and 0 <= b < n and 0 <= c < n):
                errors.append(f"Triangle {t_idx} has out-of-bounds index ({a}, {b}, {c})")
            elif a == b or b == c or a == c:
                errors.append(f"Triangle {t_idx} is degenerate ({a}, {b}, {c})")
        return errors

    def export_obj(self) -> str:
        lines = [f"# Fulcrum 3D Mesh: {self.name}", f"o {self.name}"]
        for v in self.vertices:
            lines.append(f"v {v.x:.6f} {v.y:.6f} {v.z:.6f}")
        for a, b, c in self.triangles:
            lines.append(f"f {a + 1} {b + 1} {c + 1}")
        return "\n".join(lines) + "\n"


def create_box(width: float = 1.0, height: float = 1.0, depth: float = 1.0, name: str = "box") -> Mesh:
    hw, hh, hd = width / 2.0, height / 2.0, depth / 2.0
    verts = [
        Vec3(-hw, -hh, -hd), Vec3(hw, -hh, -hd), Vec3(hw, hh, -hd), Vec3(-hw, hh, -hd),
        Vec3(-hw, -hh, hd), Vec3(hw, -hh, hd), Vec3(hw, hh, hd), Vec3(-hw, hh, hd),
    ]
    tris = [
        (0, 1, 2), (0, 2, 3),  # back
        (4, 6, 5), (4, 7, 6),  # front
        (0, 4, 5), (0, 5, 1),  # bottom
        (3, 2, 6), (3, 6, 7),  # top
        (0, 3, 7), (0, 7, 4),  # left
        (1, 5, 6), (1, 6, 2),  # right
    ]
    return Mesh(name=name, vertices=verts, triangles=tris)


def create_plane(width: float = 1.0, depth: float = 1.0, name: str = "plane") -> Mesh:
    hw, hd = width / 2.0, depth / 2.0
    verts = [Vec3(-hw, 0.0, -hd), Vec3(hw, 0.0, -hd), Vec3(hw, 0.0, hd), Vec3(-hw, 0.0, hd)]
    tris = [(0, 1, 2), (0, 2, 3)]
    return Mesh(name=name, vertices=verts, triangles=tris)
