# -*- coding: utf-8 -*-
"""
SFNL Motor V4.3 — Batch Studio GLB Generator & 4-Angle GPU Visual Auditor

For every character in SFNL_Motor_Corpo_Inteiro_V4/characters/:
1. Generates lightweight GPU WebGL Studio GLB (~6.5 MB, 90k faces, all 13 V4.3 clips + 4 morphs)
   into studio_glbs/<char_id>_studio.glb
2. Renders 4-angle (Front | Diag | Side | Back) GPU visual audit sheets of Run (V4.3) & Attack
   into blender_gpu_audit/<char_id>/audit_4angles/
3. Assembles labeled contact sheets via spritesheet_assembler.py
"""

import os
import sys
import time
import argparse
import subprocess
from pathlib import Path

BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"
PY310_EXE   = r"C:\Users\theho\AppData\Local\Programs\Python\Python310\python.EXE"
V4_ROOT     = Path(r"C:\Users\theho\OneDrive\Desktop\Modelos 3D\SFNL_Motor_Corpo_Inteiro_V4")
RENDERER    = V4_ROOT / "engine" / "blender_v4_renderer.py"
ASSEMBLER   = V4_ROOT / "engine" / "spritesheet_assembler.py"
CHARS_DIR   = V4_ROOT / "characters"
STUDIO_DIR  = V4_ROOT / "studio_glbs"
AUDIT_DIR   = V4_ROOT / "blender_gpu_audit"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chars", default="ALL", help="Comma-separated character IDs or ALL")
    ap.add_argument("--clips", default="Run,Attack", help="Audit clips to render in 4 angles")
    ap.add_argument("--skip_existing_studio", action="store_true")
    args = ap.parse_args()

    if args.chars.upper() == "ALL":
        char_ids = sorted([d.name for d in CHARS_DIR.iterdir() if d.is_dir() and (d / "personagem.glb").exists()])
    else:
        char_ids = [c.strip() for c in args.chars.split(",") if c.strip()]

    print(f"=== BATCH STUDIO GLB & 4-ANGLE GPU AUDIT ({len(char_ids)} personagens) ===")
    t_all = time.time()
    failed = []

    for idx, cid in enumerate(char_ids, 1):
        glb = CHARS_DIR / cid / "personagem.glb"
        studio_glb = STUDIO_DIR / f"{cid}_studio.glb"
        print(f"\n[{idx}/{len(char_ids)}] {cid}")

        if not (args.skip_existing_studio and studio_glb.exists()):
            t0 = time.time()
            r1 = subprocess.run([
                BLENDER_EXE, "--background", "--factory-startup", "--python", str(RENDERER), "--",
                "--glb", str(glb), "--char_id", cid, "--out_dir", str(STUDIO_DIR),
                "--mode", "preview_glb", "--preview_faces", "90000"
            ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            print(f"  preview_glb rc={r1.returncode} ({time.time()-t0:.1f}s)")
            for l in r1.stdout.splitlines():
                if "[SFNL" in l or "Error" in l:
                    print("   ", l)
            if r1.returncode != 0:
                print("  STDERR:", r1.stderr[-800:])
                failed.append((cid, "preview_glb"))
                continue

        t1 = time.time()
        r2 = subprocess.run([
            BLENDER_EXE, "--background", "--factory-startup", "--python", str(RENDERER), "--",
            "--glb", str(studio_glb), "--char_id", cid, "--out_dir", str(AUDIT_DIR),
            "--mode", "audit", "--clips", args.clips, "--preview_faces", "90000"
        ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        print(f"  audit ({args.clips}) rc={r2.returncode} ({time.time()-t1:.1f}s)")
        for l in r2.stdout.splitlines():
            if "[SFNL Audit] DONE" in l or "Error" in l:
                print("   ", l)
        if r2.returncode != 0:
            print("  STDERR:", r2.stderr[-800:])
            failed.append((cid, "audit"))
            continue

        r3 = subprocess.run([
            PY310_EXE, str(ASSEMBLER), "--mode", "audit",
            "--dir", str(AUDIT_DIR / cid / "audit_4angles")
        ], capture_output=True, text=True)
        for l in r3.stdout.splitlines():
            print("   ", l)

    print(f"\n=== CONCLUIDO em {time.time()-t_all:.1f}s | falhas={len(failed)} ===")
    if failed:
        print("Falhas:", failed)
        sys.exit(1)


if __name__ == "__main__":
    main()
