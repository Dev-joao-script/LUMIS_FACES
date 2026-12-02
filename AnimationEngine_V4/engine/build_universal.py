# -*- coding: utf-8 -*-
"""
SFNL Motor de Corpo Inteiro V4 — Universal Profile-Driven Character Builder

Generalizes V4's build.py so ANY Hi3D character ZIP (e.g. Religioso_Humano_Feminino,
Cavaleiro_Humano_Feminino, Maga_Humana_Feminina, etc.) can be:
1. Automatically analyzed in V4 coordinates (+X left, +Y up, +Z forward, height=1)
   to generate an individual editable `perfil.json` (17 joints + eye + skirt +
   per-character arm-to-garment valley curve `armx_y` / `armx_x` + `arm_low_y`).
   NEVER falls back to Escudeiro's hardcoded profile!
2. Rigged & weighted with exact V4 17-bone SFNL_HUMANOID_V1 compatibility,
   minimal arm/garment contact release (logged transparently), 4 morph targets
   (Breathing, Blink, HairSway, ClothSway), and PBR metallic-roughness maps.
3. Baked with ALL 13+ shared animations straight from `motions.py` (`evaluate()`)
   without rewriting a single animation curve!
4. Verified numerically with V4's `validate.py` & `verificar_pacote.py`.
"""

import os
import sys
import io
import json
import struct
import zipfile
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as R

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from import_obj import load_obj_zip
from motions import CLIPS, evaluate
from build import NAMES, PARENTS, smooth, GLB
from validate import validate


def _find_valley_x_slice(p, y_lo, y_hi, x_min_search, x_max_search):
    """Find the minimum-density |X| crease/valley between torso/robe and arm/hand in a Y slice."""
    m = (p[:, 1] >= y_lo) & (p[:, 1] <= y_hi)
    sub = p[m]
    if len(sub) < 30:
        return 0.5 * (x_min_search + x_max_search)
    ax = np.abs(sub[:, 0])
    # Check if outer extent even reaches x_max_search
    p98 = float(np.percentile(ax, 98))
    if p98 < x_min_search + 0.015:
        return min(0.20, p98 + 0.02)
    hi = min(x_max_search, p98 - 0.012)
    lo = min(x_min_search, hi - 0.015)
    if hi <= lo + 0.005:
        return 0.5 * (x_min_search + x_max_search)
    in_band = ax[(ax >= lo) & (ax <= hi)]
    if len(in_band) < 10:
        return 0.5 * (lo + hi)
    bins = np.linspace(lo, hi, 20)
    hist, edges = np.histogram(in_band, bins=bins)
    min_i = int(np.argmin(hist))
    return float(0.5 * (edges[min_i] + edges[min_i + 1]))


def detect_universal_v4_profile(p, char_name):
    """
    Automatic geometric landmark & arm-valley profile detector in V4 coordinates:
    +X = anatomical left, +Y = up [0..1], +Z = front.
    Produces a fully editable perfil.json compatible with V4 motions.py & expand_glb.py!
    """
    x, y, z = p[:, 0], p[:, 1], p[:, 2]

    # 1. Width & depth profile in 100 Y slices
    widths = np.zeros(100)
    depths = np.zeros(100)
    for i in range(100):
        m = (y >= i / 100.0) & (y < (i + 1) / 100.0)
        if np.sum(m) > 10:
            widths[i] = float(x[m].max() - x[m].min())
            depths[i] = float(z[m].max() - z[m].min())

    # 2. Detect Neck pinch below head peak (chibi head occupies upper ~28-40%)
    head_peak_i = int(np.argmax(widths[70:96])) + 70
    lo_n, hi_n = 56, min(76, head_peak_i - 3)
    neck_score = widths[lo_n:hi_n] + 0.8 * depths[lo_n:hi_n]
    neck_i = int(np.argmin(neck_score)) + lo_n
    neck_y = (neck_i + 0.5) / 100.0
    head_y = round(neck_y + 0.025, 4)
    head_h = 1.0 - head_y

    def geo_z_mid(mask, fallback=0.0):
        if np.sum(mask) < 15:
            return fallback
        zs = z[mask]
        return 0.5 * (float(np.percentile(zs, 4)) + float(np.percentile(zs, 96)))

    # 3. Eyes (front face around 26% above head base)
    eye_y = round(head_y + 0.25 * head_h, 4)
    eye_m = (y >= eye_y - 0.02) & (y <= eye_y + 0.02) & (np.abs(x) < 0.09)
    eye_z = round(float(np.percentile(z[eye_m], 95)) if np.sum(eye_m) > 20 else 0.09, 4)
    eye_x = 0.048

    # 4. Feet/Ankles (detect left/right separation in bottom 12%)
    foot_m_l = (y >= 0.01) & (y <= 0.11) & (x > 0.005)
    foot_m_r = (y >= 0.01) & (y <= 0.11) & (x < -0.005)
    if np.sum(foot_m_l) > 30 and np.sum(foot_m_r) > 30:
        foot_x = round(0.5 * (float(np.median(x[foot_m_l])) + abs(float(np.median(x[foot_m_r])))), 4)
        foot_z = round(0.5 * (geo_z_mid(foot_m_l, 0.0) + geo_z_mid(foot_m_r, 0.0)), 4)
    else:
        foot_x, foot_z = 0.070, 0.005

    # 5. Core spine / pelvis / leg heights proportional to neck_y
    pelvis_y = round(max(0.39, min(0.46, 0.635 * neck_y)), 4)
    spine_y  = round(pelvis_y + 0.34 * (neck_y - pelvis_y), 4)
    chest_y  = round(pelvis_y + 0.68 * (neck_y - pelvis_y), 4)
    sh_y     = round(neck_y - 0.042, 4)
    ankle_y  = round(max(0.068, 0.110 * neck_y), 4)
    knee_y   = round(ankle_y + 0.46 * (pelvis_y - ankle_y), 4)

    torso_m = (y >= pelvis_y) & (y <= sh_y) & (np.abs(x) < 0.065)
    torso_z = round(geo_z_mid(torso_m, foot_z), 4)
    head_z  = round(geo_z_mid((y >= head_y) & (y <= 0.96), torso_z), 4)

    # 6. Detect Arms & Hand bottom (scan for widest arm protrusion between 0.32 and sh_y)
    # Find where outer silhouette shows arms (check outer X at shoulder, elbow, wrist)
    def outer_arm_stats(yt, band=0.018):
        m = (y >= yt - band) & (y <= yt + band)
        if np.sum(m) < 20:
            return 0.12, torso_z
        ox = float(np.percentile(np.abs(x[m]), 98))
        om = m & (np.abs(x) >= 0.78 * ox)
        az = geo_z_mid(om, torso_z)
        return ox, az

    sh_ox, sh_z = outer_arm_stats(sh_y)
    sh_x = round(max(0.065, min(0.095, sh_ox * 0.60)), 4)

    # Estimate wrist & elbow heights proportional to torso (typical chibi wrist sits near pelvis_y)
    hand_y  = round(pelvis_y + 0.005, 4)
    elbow_y = round(0.5 * (sh_y + hand_y), 4)
    el_ox, el_z = outer_arm_stats(elbow_y)
    ha_ox, ha_z = outer_arm_stats(hand_y)

    # Check if wide robe/cape flares below pelvis_y; measure arm_low_y around hand_y - 0.095
    arm_low_y = round(max(0.30, hand_y - 0.098), 4)
    el_x = round(max(sh_x + 0.028, min(0.145, el_ox - 0.025)), 4)
    ha_x = round(max(el_x + 0.018, min(0.175, ha_ox - 0.025)), 4)

    # 7. Automatically trace the character-specific Arm-vs-Torso/Robe valley curve `armx(y)`!
    armx_y = [0.30, 0.325, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44, 0.50, 0.54, 0.56, 0.65, 0.72]
    armx_x = []
    for yk in armx_y:
        if yk <= arm_low_y - 0.01:
            armx_x.append(0.20)
        elif yk >= head_y:
            armx_x.append(0.095)
        elif yk >= sh_y - 0.02:
            armx_x.append(round(sh_x * 0.80, 4))
        else:
            # Interpolate expected inner arm boundary between shoulder and hand
            u = np.clip((sh_y - yk) / max(0.05, sh_y - arm_low_y), 0.0, 1.0)
            ax_center = sh_x + u * (ha_x - sh_x)
            # Search valley slightly inward of arm centerline (clamped to avoid slicing into narrow waist!)
            v_lo = max(0.068, sh_x * 0.92, ax_center - 0.042)
            v_hi = max(v_lo + 0.012, ax_center - 0.012)
            vx = _find_valley_x_slice(p, yk - 0.012, yk + 0.012, v_lo, v_hi)
            armx_x.append(round(vx, 4))

    # Enforce monotonic smooth taper from hand upward to armpit (prevents jagged seam cuts!)
    for i in range(len(armx_x) - 3, 1, -1):
        if armx_y[i] >= arm_low_y and armx_y[i] <= sh_y - 0.03:
            # Blend slightly with neighbors for clean anatomical contour
            armx_x[i] = round(0.25 * armx_x[i - 1] + 0.50 * armx_x[i] + 0.25 * armx_x[i + 1], 4)

    # Detect wide skirt/robe presence (width at y in [0.16, 0.30] vs feet)
    skirt_w = float(np.max(widths[16:30]))
    has_long_robe = bool(skirt_w > foot_x * 2.0 + 0.11)

    pelvis = [0.0, pelvis_y, torso_z]
    spine  = [0.0, spine_y,  torso_z]
    chest  = [0.0, chest_y,  torso_z]
    head   = [0.0, head_y,   round(0.5 * (torso_z + head_z), 4)]
    arm_l  = [
        [sh_x, sh_y, round(sh_z, 4)],
        [el_x, elbow_y, round(el_z, 4)],
        [ha_x, hand_y, round(ha_z + 0.012, 4)],
    ]
    arm_r  = [[-ax, ay, az] for ax, ay, az in arm_l]
    leg_l  = [
        [round(foot_x * 0.86, 4), pelvis_y, round(torso_z, 4)],
        [round(foot_x * 0.93, 4), knee_y,   round(foot_z, 4)],
        [foot_x,                  ankle_y,  round(foot_z, 4)],
    ]
    leg_r  = [[-lx, ly, lz] for lx, ly, lz in leg_l]

    joints = [[0.0, 0.0, 0.0], pelvis, spine, chest, head] + arm_l + arm_r + leg_l + leg_r

    return {
        "character": char_name,
        "names": NAMES,
        "parents": PARENTS,
        "joints": joints,
        "eye": [eye_x, eye_y, eye_z],
        "skirt": round(pelvis_y - 0.09, 4),
        "has_long_robe": has_long_robe,
        "armx_y": armx_y,
        "armx_x": armx_x,
        "arm_low_y": arm_low_y,
        "notes": "Auto-detected universal V4 profile (+X left, +Y up, +Z forward, height=1). Edit joints/armx_x/arm_low_y and re-run build_universal.py without touching original ZIP.",
    }


def compute_universal_weights(p, pr):
    """Profile-driven 17-bone skinning using pr['armx_y'], pr['armx_x'], pr['arm_low_y'] (no hardcoded characters!)."""
    x, y, z = p.T
    a = np.abs(x)
    j = np.asarray(pr["joints"], dtype=np.float32)
    w = np.zeros((len(p), 17), np.float32)

    leg = 1.0 - smooth(y, j[1, 1] - 0.12, j[1, 1] + 0.025)
    head = smooth(y, j[4, 1] - 0.035, j[4, 1] + 0.028)
    chest = smooth(y, j[2, 1] - 0.01, j[3, 1] - 0.015)
    spine = smooth(y, j[1, 1] - 0.02, j[2, 1] + 0.025) * (1.0 - chest)
    torso = (1.0 - leg) * (1.0 - head)

    w[:, 1] = torso * (1.0 - chest - spine)
    w[:, 2] = torso * spine
    w[:, 3] = torso * chest
    w[:, 4] = head

    # Profile-driven arm valley separation curve!
    armx_y = pr.get("armx_y", [0.30, 0.325, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44, 0.50, 0.54, 0.56, 0.65, 0.72])
    armx_x = pr.get("armx_x", [0.20, 0.145, 0.137, 0.13, 0.116, 0.115, 0.108, 0.104, 0.076, 0.065, 0.055, 0.055, 0.09])
    low = float(pr.get("arm_low_y", 0.33))

    armx = np.interp(y, armx_y, armx_x)
    width = np.interp(y, [0.30, 0.51, 0.58, 0.65], [0.006, 0.008, 0.025, 0.04])
    arm = smooth(a, armx, armx + width) * smooth(y, low, low + 0.007) * (1.0 - smooth(y, 0.65, 0.705))
    arm = np.where(y < 0.51, (arm > 0.5).astype(np.float32), arm)
    arm *= (1.0 - head)
    w *= (1.0 - arm[:, None])

    l = smooth(x, -0.012, 0.012)
    for sign, side, bones in [(1, l, [5, 6, 7, 11, 12, 13]), (-1, 1.0 - l, [8, 9, 10, 14, 15, 16])]:
        up, fore, hand, thigh, shin, foot = bones
        handw = 1.0 - smooth(y, j[hand, 1] - 0.005, j[hand, 1] + 0.025)
        upw = smooth(y, j[fore, 1] - 0.035, j[fore, 1] + 0.038) * (1.0 - handw)
        w[:, up]   += arm * side * upw
        w[:, fore] += arm * side * (1.0 - handw - upw)
        w[:, hand] += arm * side * handw

        footw = 1.0 - smooth(y, j[foot, 1] - 0.015, j[foot, 1] + 0.032)
        thighw = smooth(y, j[shin, 1] - 0.035, j[shin, 1] + 0.045) * (1.0 - footw)
        w[:, thigh] += leg * side * (1.0 - arm) * thighw
        w[:, shin]  += leg * side * (1.0 - arm) * (1.0 - footw - thighw)
        w[:, foot]  += leg * side * (1.0 - arm) * footw

    # Keep top 4 influences & normalize strictly to 1.0
    idx = np.argsort(w, axis=1)[:, -4:][:, ::-1].astype(np.uint16)
    vals = np.take_along_axis(w, idx, axis=1)
    rsum = vals.sum(1, keepdims=True)
    # Fallback safety for any zero-weight vertex
    zero_m = rsum[:, 0] < 1e-8
    if np.any(zero_m):
        idx[zero_m, 0] = 1
        vals[zero_m, 0] = 1.0
        rsum = vals.sum(1, keepdims=True)
    vals /= np.maximum(rsum, 1e-8)
    return idx, vals.astype("f4")


def compute_universal_morphs(p, pr):
    """Profile-driven 4 morph targets: Breathing, Blink, HairSway, ClothSway (compatible with V4 motions.py)."""
    x, y, z = p.T
    a = np.abs(x)
    j = np.asarray(pr["joints"], dtype=np.float32)
    m = np.zeros((4, len(p), 3), np.float32)

    chest_y = float(j[3, 1])
    head_y = float(j[4, 1])
    pelvis_y = float(j[1, 1])

    # 0: Breathing (localized chest only, never global scale!)
    t = np.exp(-((y - (chest_y - 0.02)) / 0.085) ** 2) * np.exp(-(x / 0.10) ** 4)
    m[0, :, 2] = 0.0040 * t * smooth(z, 0.0, 0.07)
    m[0, :, 1] = 0.0018 * t

    # 1: Blink (localized eye band from profile['eye'])
    ex, ey, ez = pr["eye"]
    eye = np.exp(-((a - ex) / 0.028) ** 4 - ((y - ey) / 0.016) ** 4) * smooth(z, ez - 0.025, ez + 0.005)
    m[1, :, 1] = -(y - ey) * 0.86 * eye

    # 2: HairSway (restricted to lower/back hair silhouette; skull/face untouched)
    hair = smooth(y, head_y, head_y + 0.07) * (1.0 - smooth(y, 0.88, 0.98)) * np.maximum(
        smooth(a, 0.08, 0.13), 1.0 - smooth(z, -0.05, 0.015)
    )
    m[2, :, 0] = 0.0035 * hair
    m[2, :, 2] = 0.0015 * hair

    # 3: ClothSway (lower robe/skirt hem)
    cloth_top = pelvis_y - 0.01
    skirt = (1.0 - smooth(y, 0.22, cloth_top)) * smooth(y, 0.09, 0.16) * smooth(a, 0.070, 0.13)
    m[3, :, 2] = 0.006 * skirt
    m[3, :, 0] = 0.002 * np.sign(x) * skirt
    return m


def build_character_universal(zip_path, out_dir, char_id, profile_override=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"[SFNL BuildUniversal] Loading original Hi3D ZIP: {zip_path}")
    p, uv, f, tex_bytes, lo, hi = load_obj_zip(str(zip_path))
    print(f"[SFNL BuildUniversal] Loaded {len(p):,} verts, {len(f):,} faces | orig_lo={np.round(lo,4)}, orig_hi={np.round(hi,4)}")

    prof_path = out_dir / "perfil.json"
    if profile_override and Path(profile_override).exists():
        pr = json.loads(Path(profile_override).read_text(encoding="utf-8"))
        print(f"[SFNL BuildUniversal] Loaded custom profile: {profile_override}")
    elif prof_path.exists():
        pr = json.loads(prof_path.read_text(encoding="utf-8"))
        print(f"[SFNL BuildUniversal] Loaded existing editable profile: {prof_path}")
    else:
        pr = detect_universal_v4_profile(p, char_id)
        print(f"[SFNL BuildUniversal] Auto-detected profile for {char_id}: arm_low_y={pr['arm_low_y']}, eye={pr['eye']}, long_robe={pr['has_long_robe']}")

    ids, w = compute_universal_weights(p, pr)
    mo = compute_universal_morphs(p, pr)
    joints = np.asarray(pr["joints"], dtype=np.float32)

    # Release fused contact faces between gloves/sleeves and robe/torso below elbow (transparently logged!)
    ar = np.sum(w * np.isin(ids, [5, 6, 7, 8, 9, 10]), axis=1) > 0.5
    mixed = ar[f].any(1) & (~ar[f]).any(1)
    elbow_y = float(joints[6, 1])
    low_y = float(pr.get("arm_low_y", 0.33))
    cut = mixed & (p[f, 1].max(1) < elbow_y - 0.01) & (p[f, 1].min(1) > low_y - 0.03)
    original_faces = int(len(f))
    f = f[~cut].copy()
    pr["released_contact_faces"] = int(cut.sum())
    pr["released_contact_pct"] = round(100.0 * int(cut.sum()) / max(1, original_faces), 4)
    pr["original_faces"] = original_faces
    print(f"[SFNL BuildUniversal] Released fused contact faces: {pr['released_contact_faces']} ({pr['released_contact_pct']}%)")

    # Compute smooth vertex normals
    n = np.zeros_like(p)
    a = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], a)
    length = np.linalg.norm(n, axis=1, keepdims=True)
    n /= np.maximum(length, 1e-10)
    n[length[:, 0] < 1e-10] = [0, 1, 0]
    del a

    # Assemble V4-compliant GLB with ALL 13+ shared clips from motions.py!
    g = GLB()
    j = g.j
    pos  = g.add(p, "VEC3", target=34962, bounds=True)
    norm = g.add(n, "VEC3", target=34962)
    tex  = g.add(uv, "VEC2", target=34962)
    ji   = g.add(ids, "VEC4", 5123, 34962)
    we   = g.add(w, "VEC4", target=34962)
    ind  = g.add(f.ravel(), "SCALAR", 5125, 34963, bounds=True)
    targets = [{"POSITION": g.add(arr, "VEC3", bounds=True)} for arr in mo]

    iv = np.repeat(np.eye(4, dtype=np.float32)[None], len(joints), axis=0)
    iv[:, :3, 3] = -joints
    ib = g.add(iv.transpose(0, 2, 1).reshape(-1, 16), "MAT4")
    image = g.view(tex_bytes)

    with zipfile.ZipFile(str(zip_path)) as z:
        znames = set(z.namelist())
        if "roughness_1.png" in znames:
            rr = Image.open(io.BytesIO(z.read("roughness_1.png"))).convert("L").resize((2048, 2048))
        else:
            rr = Image.new("L", (512, 512), 184)  # Default matte roughness ~0.72
        if "metallic_2.png" in znames:
            mm = Image.open(io.BytesIO(z.read("metallic_2.png"))).convert("L").resize((2048, 2048))
        else:
            mm = Image.new("L", rr.size, 18)  # Default subtle metallic ~0.07
        if mm.size != rr.size:
            mm = mm.resize(rr.size)
        img = Image.merge("RGB", (Image.new("L", rr.size, 255), rr, mm))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        mr = g.view(buf.getvalue())

    j.update(
        scene=0,
        scenes=[{"nodes": [0, 1]}],
        nodes=[{"name": char_id, "mesh": 0, "skin": 0}],
        meshes=[{
            "name": char_id,
            "primitives": [{
                "attributes": {"POSITION": pos, "NORMAL": norm, "TEXCOORD_0": tex, "JOINTS_0": ji, "WEIGHTS_0": we},
                "indices": ind, "material": 0, "targets": targets
            }],
            "weights": [0] * 4,
            "extras": {"targetNames": ["Breathing", "Blink", "HairSway", "ClothSway"]}
        }],
        skins=[{"name": "SFNL_HUMANOID_V1", "joints": list(range(1, 18)), "skeleton": 1, "inverseBindMatrices": ib}],
        images=[{"bufferView": image, "mimeType": "image/jpeg"}, {"bufferView": mr, "mimeType": "image/png"}],
        textures=[{"source": 0}, {"source": 1}],
        materials=[{
            "name": "Hi3D PBR",
            "doubleSided": True,
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0},
                "metallicRoughnessTexture": {"index": 1},
                "metallicFactor": 1, "roughnessFactor": 1
            }
        }],
        animations=[]
    )

    for i, nm in enumerate(NAMES):
        par = PARENTS[i]
        nd = {"name": nm, "translation": (joints[i] - (joints[par] if par >= 0 else 0)).tolist()}
        ch = [k + 1 for k, px in enumerate(PARENTS) if px == i]
        if ch:
            nd["children"] = ch
        j["nodes"].append(nd)

    # Bake ALL shared V4 clips directly from motions.evaluate() without rewriting any animation!
    for name2, (dur, loop) in CLIPS.items():
        ts = np.linspace(0, dur, round(dur * 30) + 1, dtype="f4")
        poses = [evaluate(pr, name2, float(t / dur)) for t in ts]
        ti = g.add(ts, "SCALAR", bounds=True)
        anim = {
            "name": name2, "channels": [], "samplers": [],
            "extras": {"loop": loop, "duration": dur, "event": "AttackImpact@0.391s" if name2 == "Attack" else None}
        }
        def chan(node, path, vals, typ):
            oi = g.add(vals, typ)
            si = len(anim["samplers"])
            anim["samplers"].append({"input": ti, "output": oi, "interpolation": "LINEAR"})
            anim["channels"].append({"sampler": si, "target": {"node": node, "path": path}})
        for k, nm in enumerate(NAMES):
            q = R.from_matrix(np.stack([p0[0][k, :3, :3] for p0 in poses])).as_quat()
            for l in range(1, len(q)):
                if q[l - 1] @ q[l] < 0:
                    q[l] *= -1
            chan(k + 1, "rotation", q, "VEC4")
            if nm == "Pelvis":
                chan(k + 1, "translation", np.stack([p0[0][k, :3, 3] for p0 in poses]), "VEC3")
        chan(0, "weights", np.stack([p0[2] for p0 in poses]).ravel(), "SCALAR")
        j["animations"].append(anim)

    glb_out = out_dir / "personagem.glb"
    g.save(glb_out)
    prof_path.write_text(json.dumps(pr, indent=2, ensure_ascii=False), encoding="utf-8")
    val_res = validate(glb_out, prof_path)
    (out_dir / "validacao.json").write_text(json.dumps(val_res, indent=2), encoding="utf-8")
    print(f"[SFNL BuildUniversal] DONE {char_id}: {len(CLIPS)} clips baked, max_weight_err={val_res['max_weight_error']:.2e}, size={glb_out.stat().st_size/1e6:.2f} MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--char_id", required=True)
    ap.add_argument("--profile", default=None)
    args = ap.parse_args()
    build_character_universal(args.zip, args.out_dir, args.char_id, args.profile)


if __name__ == "__main__":
    main()
