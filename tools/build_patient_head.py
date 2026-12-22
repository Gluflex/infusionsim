"""Build the head of the patient in the 3D view from the CC0 data of the MakeHuman project.

Display only. Nothing made here enters a result of the simulator.

What it does: takes the MakeHuman base mesh, lays the macro targets of a child of a given age over it with the
weights MakeHuman itself uses (apps/human.py, _setAgeVals: 1 year = baby, 10 years = child, linear in between;
gender half male and half female), closes the eyes with the two eye closure targets, fits eyebrows, eyelashes and
hair to the changed mesh with the rule of the .mhclo files, cuts the head and neck off the body and writes one
binary glTF file (.glb) with its textures.

Inputs (not part of this repository; all CC0 according to the LICENSE.md of the MakeHuman repository, section C,
and the asset pack list of the project):
  --repo-data   folder with a copy of makehuman/data of https://github.com/makehumancommunity/makehuman, at least
                3dobjs/base.obj, targets/macrodetails/caucasian-{male,female}-{baby,child}.target,
                targets/macrodetails/universal-{male,female}-{baby,child}-averagemuscle-averageweight.target and
                targets/expression/units/caucasian/eye-{left,right}-closure.target
  --assets      the unpacked "makehuman system assets" pack (makehuman_system_assets_cc0.zip) with skins/, hair/,
                eyebrows/ and eyelashes/

Run:  python tools/build_patient_head.py --repo-data <dir> --assets <dir> --out src/infusionsim/viewer/assets
The defaults give the file that is in the repository. Age, skin, hair and colours are choices for the drawing.
The input files are downloads: run this with "python -I".
"""
from __future__ import annotations

import argparse
import io
import json
import struct
from pathlib import Path

import numpy as np

DM = 0.1                                 # MakeHuman lengths are in decimetres


def read_obj(path: Path):
    """Vertices, texture coordinates and faces (lists of (vertex, uv) index pairs, 0-based) by group."""
    v, vt, faces, group = [], [], {}, "default"
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("v "):
                v.append([float(x) for x in line.split()[1:4]])
            elif line.startswith("vt "):
                vt.append([float(x) for x in line.split()[1:3]])
            elif line.startswith("g "):
                group = line.split()[1]
            elif line.startswith("f "):
                face = []
                for w in line.split()[1:]:
                    p = w.split("/")
                    face.append((int(p[0]) - 1, int(p[1]) - 1 if len(p) > 1 and p[1] else -1))
                faces.setdefault(group, []).append(face)
    return np.array(v), np.array(vt), faces


def read_target(path: Path, n: int) -> np.ndarray:
    d = np.zeros((n, 3))
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            w = line.split()
            if len(w) == 4 and not line.startswith("#"):
                d[int(w[0])] = [float(w[1]), float(w[2]), float(w[3])]
    return d


def fit_proxy(mhclo: Path, coords: np.ndarray) -> np.ndarray:
    """Vertex positions of a proxy (hair, eyebrows, ...) on the changed base mesh, as MakeHuman computes them:
    weighted mean of three base vertices plus an offset scaled per axis by a reference distance."""
    scale = np.ones(3)
    rows, in_verts = [], False
    with open(mhclo, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            w = line.split()
            if not w or line.startswith("#"):
                continue
            if w[0] in ("x_scale", "y_scale", "z_scale"):
                ax = "xyz".index(w[0][0])
                scale[ax] = abs(coords[int(w[1]), ax] - coords[int(w[2]), ax]) / float(w[3])
            elif w[0] == "verts":
                in_verts = True
            elif in_verts:
                try:
                    nums = [float(x) for x in w]
                except ValueError:
                    in_verts = False
                    continue
                rows.append(nums)
    out = np.zeros((len(rows), 3))
    for i, r in enumerate(rows):
        if len(r) == 1:
            out[i] = coords[int(r[0])]
        else:
            a, b, c = int(r[0]), int(r[1]), int(r[2])
            out[i] = coords[a] * r[3] + coords[b] * r[4] + coords[c] * r[5] + scale * np.array(r[6:9])
    return out


def triangles(faces):
    tris = []
    for f in faces:
        for k in range(1, len(f) - 1):
            tris.append((f[0], f[k], f[k + 1]))
    return tris


def vertex_normals(pos: np.ndarray, tris) -> np.ndarray:
    idx = np.array([[c[0] for c in t] for t in tris])
    n = np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]])
    out = np.zeros_like(pos)
    for k in range(3):
        np.add.at(out, idx[:, k], n)
    ln = np.linalg.norm(out, axis=1, keepdims=True)
    return out / np.where(ln > 0, ln, 1.0)


def to_view(p: np.ndarray) -> np.ndarray:
    """MakeHuman axes (y up, face to +z, decimetres) to the head axes of the viewer (face to +y, crown to -z, m)."""
    return np.column_stack([p[:, 0], p[:, 2], -p[:, 1]]) * DM


def rot_view(n: np.ndarray) -> np.ndarray:
    return np.column_stack([n[:, 0], n[:, 2], -n[:, 1]])


def split_mesh(pos, nrm, uv, tris):
    """One vertex per (position, uv) pair. Returns positions, normals, uvs, triangle indices."""
    key, p, n, t, idx = {}, [], [], [], []
    for tri in tris:
        for vi, ti in tri:
            k = (vi, ti)
            if k not in key:
                key[k] = len(p)
                p.append(pos[vi])
                n.append(nrm[vi])
                t.append(uv[ti] if ti >= 0 else (0.0, 0.0))
            idx.append(key[k])
    return np.array(p, dtype=np.float32), np.array(n, dtype=np.float32), np.array(t, dtype=np.float32), np.array(idx, dtype=np.uint32)


def image_bytes(path: Path, size: int, fmt: str, box=None, tint=None, quality: int = 88, paint=None, alpha_factor: float = 1.0):
    """A texture, cut to box (u0, v0, u1, v1), scaled to at most size pixels, as JPEG or PNG bytes."""
    from PIL import Image
    im = Image.open(path)
    im = im.convert("RGBA" if fmt == "PNG" else "RGB")
    if box is not None:
        w, h = im.size
        u0, v0, u1, v1 = box
        im = im.crop((int(u0 * w), int((1 - v1) * h), int(u1 * w), int((1 - v0) * h)))
    s = size / max(im.size)
    if s < 1:
        im = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.LANCZOS)
    if tint is not None or paint is not None or alpha_factor != 1.0:
        a = np.asarray(im).astype(np.float32)
        if tint is not None:
            a[..., :3] = np.clip(a[..., :3] * np.array(tint, dtype=np.float32), 0, 255)
        if paint is not None:
            a[..., :3] = np.array(paint, dtype=np.float32)
        if alpha_factor != 1.0 and a.shape[-1] == 4:
            a[..., 3] = np.clip(a[..., 3] * alpha_factor, 0, 255)
        im = Image.fromarray(a.astype(np.uint8), im.mode)
    buf = io.BytesIO()
    if fmt == "PNG":
        im.save(buf, "PNG", optimize=True)
    else:
        im.save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue()


class Glb:
    """A minimal writer for binary glTF 2.0: one node, one mesh, one primitive per part."""

    def __init__(self):
        self.bin = bytearray()
        self.views, self.accessors, self.images, self.textures, self.materials, self.prims = [], [], [], [], [], []

    def _view(self, data: bytes, target=None) -> int:
        while len(self.bin) % 4:
            self.bin.append(0)
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)}
        if target:
            v["target"] = target
        self.bin += data
        self.views.append(v)
        return len(self.views) - 1

    def _acc(self, arr: np.ndarray, kind: str, target: int, minmax: bool = False) -> int:
        a = {"bufferView": self._view(arr.tobytes(), target), "componentType": 5125 if arr.dtype == np.uint32 else 5126,
             "count": int(arr.shape[0]), "type": kind}
        if minmax:
            a["min"], a["max"] = [float(x) for x in arr.min(axis=0)], [float(x) for x in arr.max(axis=0)]
        self.accessors.append(a)
        return len(self.accessors) - 1

    def add(self, name, pos, nrm, uv, idx, image: bytes, mime: str, alpha: str, double_sided: bool, roughness: float):
        self.images.append({"bufferView": self._view(image), "mimeType": mime, "name": name})
        self.textures.append({"source": len(self.images) - 1, "sampler": 0})
        m = {"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": len(self.textures) - 1},
                                                    "metallicFactor": 0.0, "roughnessFactor": roughness},
             "doubleSided": double_sided}
        if alpha != "OPAQUE":
            m["alphaMode"] = alpha
            if alpha == "MASK":
                m["alphaCutoff"] = 0.35
        self.materials.append(m)
        uv = uv.copy()
        uv[:, 1] = 1.0 - uv[:, 1]                 # glTF: v runs down
        self.prims.append({"attributes": {"POSITION": self._acc(pos, "VEC3", 34962, True),
                                          "NORMAL": self._acc(nrm, "VEC3", 34962),
                                          "TEXCOORD_0": self._acc(uv, "VEC2", 34962)},
                           "indices": self._acc(idx, "SCALAR", 34963), "material": len(self.materials) - 1})

    def write(self, path: Path, extras: dict):
        doc = {"asset": {"version": "2.0", "generator": "infusionsim tools/build_patient_head.py", "extras": extras},
               "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "patient_head"}],
               "meshes": [{"name": "patient_head", "primitives": self.prims}], "materials": self.materials,
               "textures": self.textures, "images": self.images,
               "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
               "accessors": self.accessors, "bufferViews": self.views, "buffers": [{"byteLength": len(self.bin)}]}
        js = json.dumps(doc, separators=(",", ":")).encode("utf-8")
        js += b" " * (-len(js) % 4)
        body = bytes(self.bin) + b"\0" * (-len(self.bin) % 4)
        with open(path, "wb") as fh:
            fh.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(body)))
            fh.write(struct.pack("<I4s", len(js), b"JSON") + js)
            fh.write(struct.pack("<I4s", len(body), b"BIN\0") + body)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo-data", required=True)
    ap.add_argument("--assets", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--age", type=float, default=7.0, help="years, 1 to 10")
    ap.add_argument("--skin", default="young_caucasian_male/young_lightskinned_male_diffuse.png")
    ap.add_argument("--hair", default="short02")
    ap.add_argument("--eyebrows", default="eyebrow001")
    ap.add_argument("--eyelashes", default="eyelashes01")
    ap.add_argument("--eye-closure", type=float, default=1.0)
    # the tint brings the median of the skin texture to the skin colour of the arm in the scene (#d49c7a)
    ap.add_argument("--skin-tint", default="0.934,0.896,0.855", help="factor per colour channel on the skin texture")
    ap.add_argument("--hair-tint", default="1,1,1")
    ap.add_argument("--brow-colour", default="92,64,48", help="r,g,b from 0 to 255: paint the eyebrows in this colour")
    ap.add_argument("--brow-alpha", type=float, default=0.75, help="factor on the opacity of the eyebrows")
    ap.add_argument("--neck-below-dm", type=float, default=0.6, help="how far below the neck joint the neck is kept, dm")
    ap.add_argument("--neck-radius-dm", type=float, default=0.62, help="radius round the neck axis that is kept, dm")
    ap.add_argument("--texture-px", type=int, default=1024)
    a = ap.parse_args()
    data, assets, out = Path(a.repo_data), Path(a.assets), Path(a.out)
    if not 1.0 <= a.age <= 10.0:
        raise SystemExit("--age must lie between 1 and 10 years")

    base, base_uv, groups = read_obj(data / "3dobjs" / "base.obj")
    n = len(base)
    # weights as in MakeHuman: age slider 0 = 1 year (baby), 0.1875 = 10 years (child)
    slider = (a.age - 1.0) / 48.0
    baby = max(0.0, 1.0 - slider * 5.333)
    child = min(1.0, 5.333 * slider)
    coords = base.copy()
    used = []
    for gender in ("male", "female"):
        for age, w_age in (("baby", baby), ("child", child)):
            w = 0.5 * w_age
            for name in (f"caucasian-{gender}-{age}", f"universal-{gender}-{age}-averagemuscle-averageweight"):
                coords += w * read_target(data / "targets" / "macrodetails" / f"{name}.target", n)
                used.append((name, round(w, 4)))
    for side in ("left", "right"):
        coords += a.eye_closure * read_target(data / "targets" / "expression" / "units" / "caucasian" / f"eye-{side}-closure.target", n)

    body = groups["body"]
    body_tris = triangles(body)
    nrm = vertex_normals(coords, body_tris)

    def joint(name):
        idx = sorted({v for f in groups[name] for v, _ in f})
        return coords[idx].mean(axis=0)

    head_j, neck_j = joint("joint-head"), joint("joint-neck")
    body_idx = sorted({v for f in body for v, _ in f})
    ys = coords[body_idx, 1]
    print(f"age {a.age:g} y: baby {baby:.3f}, child {child:.3f}; stature {DM * (ys.max() - ys.min()):.3f} m; "
          f"joint-head {np.round(head_j * DM, 3)}, joint-neck {np.round(neck_j * DM, 3)} (m, MakeHuman axes)")

    # head and neck: everything from just above the neck joint upwards (the chin lies above it), and below that only
    # what lies close to the axis of the neck, so that the shoulders stay out (they would show through the gown)
    y_cut = neck_j[1] - a.neck_below_dm
    axis = head_j - neck_j
    rel = coords - neck_j
    along = rel @ axis / (axis @ axis)
    radial = np.linalg.norm(rel - np.outer(along, axis), axis=1)
    keep = (coords[:, 1] > neck_j[1] + 0.1) | ((coords[:, 1] > y_cut) & (radial < a.neck_radius_dm))
    head_tris = [t for t in body_tris if all(keep[v] for v, _ in t)]
    head_v = sorted({v for t in head_tris for v, _ in t})
    hp = coords[head_v]
    print(f"cut at y = {y_cut * DM:.3f} m; head: {len(head_tris)} triangles; width {DM * np.ptp(hp[:, 0]):.3f} m, "
          f"height {DM * np.ptp(hp[:, 1]):.3f} m, depth {DM * np.ptp(hp[:, 2]):.3f} m")
    origin = head_j.copy()                      # origin of the output: the head joint (top of the neck)
    skull = hp[hp[:, 1] > head_j[1] + 0.2]
    print(f"skull above the ears: width {DM * np.ptp(skull[:, 0]):.3f} m, depth {DM * np.ptp(skull[:, 2]):.3f} m")

    def view_pos(p):
        return to_view(p - origin).astype(np.float32)

    glb = Glb()
    tint = [float(x) for x in a.skin_tint.split(",")]
    # skin: cut the texture to the part the head uses
    uvs = np.array([base_uv[t] for tri in head_tris for _, t in tri])
    m = 0.01
    box = (max(0.0, uvs[:, 0].min() - m), max(0.0, uvs[:, 1].min() - m), min(1.0, uvs[:, 0].max() + m), min(1.0, uvs[:, 1].max() + m))
    p, nn, uv, idx = split_mesh(coords, nrm, base_uv, head_tris)
    uv = (uv - np.array(box[:2])) / (np.array(box[2:]) - np.array(box[:2]))
    glb.add("skin", view_pos(p), rot_view(nn).astype(np.float32), uv.astype(np.float32), idx,
            image_bytes(assets / "skins" / a.skin, a.texture_px, "JPEG", box=box, tint=tint), "image/jpeg", "OPAQUE", False, 0.62)

    def proxy(kind, name, px, alpha, rough, tint_=None, paint=None, alpha_factor=1.0):
        folder = assets / kind / name
        pos = fit_proxy(folder / f"{name}.mhclo", coords)
        _, puv, pgroups = read_obj(folder / f"{name}.obj")
        tris = triangles([f for fs in pgroups.values() for f in fs])
        pn = vertex_normals(pos, tris)
        tex = next(f for f in sorted(folder.glob("*.png")) if "normal" not in f.name)
        p_, n_, uv_, idx_ = split_mesh(pos, pn, puv, tris)
        glb.add(kind, view_pos(p_), rot_view(n_).astype(np.float32), uv_, idx_, image_bytes(tex, px, "PNG", tint=tint_, paint=paint, alpha_factor=alpha_factor), "image/png",
                alpha, True, rough)
        print(f"{kind} {name}: {len(pos)} vertices, {len(tris)} triangles, texture {tex.name}")

    proxy("hair", a.hair, 1024, "BLEND", 0.55, [float(x) for x in a.hair_tint.split(",")])
    proxy("eyebrows", a.eyebrows, 512, "BLEND", 0.7, paint=[float(x) for x in a.brow_colour.split(",")] if a.brow_colour else None,
          alpha_factor=a.brow_alpha)
    proxy("eyelashes", a.eyelashes, 512, "BLEND", 0.7)

    out.mkdir(parents=True, exist_ok=True)
    extras = {
        "note": "Display only. Head of the patient in the infusionsim 3D view.",
        "source": "MakeHuman base mesh hm08, macro targets and assets, https://github.com/makehumancommunity/makehuman and the "
                  "MakeHuman system assets pack. Released as CC0 1.0 by the MakeHuman project.",
        "age_years": a.age, "targets": used, "eye_closure": a.eye_closure, "skin": a.skin, "hair": a.hair,
        "eyebrows": a.eyebrows, "eyelashes": a.eyelashes, "skin_tint": a.skin_tint, "hair_tint": a.hair_tint,
        "brow_colour": a.brow_colour, "brow_alpha": a.brow_alpha,
        "axes": "x to the patient's left, y face forward, z from crown (-) to chin (+); metres; origin at the head joint",
    }
    path = out / "patient_head.glb"
    glb.write(path, extras)
    print(f"written {path}, {path.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
