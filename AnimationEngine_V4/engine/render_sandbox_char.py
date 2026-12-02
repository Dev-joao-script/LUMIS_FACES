# -*- coding: utf-8 -*-
"""
Blender 4.2 GPU Worker: Render compact 256x256 RGBA 8-direction spritesheets
for the SfNL 10x10 3D Isometric Battle Sandbox.

Renders 6 core battle clips (CombatIdle, Run, Attack, Casting, HitLight, Dead) x 8 real angles
directly from studio_glbs/<char_id>_studio.glb in ~25 seconds on RTX 4050!
"""

import os
import sys
import math
import time
import argparse
import bpy
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from blender_v4_renderer import (
    DIRECTIONS_8, clear_scene, import_v4_glb, setup_render_scene,
    detect_character_facing_offset, point_ortho_camera, activate_clip_at_phase
)

SANDBOX_CLIPS = [
    ("CombatIdle", 6, True),
    ("Run",        8, True),
    ("Attack",     8, False),
    ("Casting",    6, True),
    ("HitLight",   4, False),
    ("Dead",       1, True),
]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--glb", required=True)
    p.add_argument("--char_id", required=True)
    p.add_argument("--tmp_frames_dir", required=True)
    p.add_argument("--frame_size", type=int, default=256)
    p.add_argument("--elevation_deg", type=float, default=24.0)
    return p.parse_args(argv)


def main():
    t0 = time.time()
    args = parse_args()
    clear_scene()
    arm_obj, mesh_obj, arm_actions, sk_actions = import_v4_glb(args.glb)

    target_z, _, _ = detect_character_facing_offset(mesh_obj)
    cam_o = setup_render_scene(
        res_x=args.frame_size, res_y=args.frame_size,
        ortho_scale=1.32, samples=8
    )

    out_char = os.path.join(args.tmp_frames_dir, args.char_id)
    os.makedirs(out_char, exist_ok=True)
    total_f = 0

    for cname, nframes, is_loop in SANDBOX_CLIPS:
        if cname not in arm_actions:
            print(f"[WARN] Clip {cname} missing on {args.char_id}")
            continue
        if nframes == 1:
            phases = [0.0]
        elif is_loop:
            phases = [i / float(nframes) for i in range(nframes)]
        else:
            phases = [i / float(nframes - 1) for i in range(nframes)]

        for fi, u in enumerate(phases):
            activate_clip_at_phase(arm_obj, mesh_obj, arm_actions, sk_actions, cname, u)
            for d in DIRECTIONS_8:
                point_ortho_camera(cam_o, d["azimuth_deg"], elevation_deg=args.elevation_deg, target_z=target_z)
                fp = os.path.join(out_char, f"{cname}_Seq{d['seq']}_f{fi:02d}.png")
                bpy.context.scene.render.filepath = fp
                bpy.ops.render.render(write_still=True)
                total_f += 1

    print(f"[SFNL SandboxRender] {args.char_id}: {total_f} frames in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
