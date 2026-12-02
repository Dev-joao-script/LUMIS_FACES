# -*- coding: utf-8 -*-
r"""
Batch export compact 8-direction animated PNG RGBA spritesheets for ALL 10 V4.3 characters
directly into C:\Users\theho\OneDrive\Desktop\ffdt\fft_unity\bin\Sprites\
"""

import os
import sys
import json
import time
import shutil
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"
V4_ROOT     = Path(r"C:\Users\theho\OneDrive\Desktop\Modelos 3D\SFNL_Motor_Corpo_Inteiro_V4")
STUDIO_DIR  = V4_ROOT / "studio_glbs"
WORKER_PY   = V4_ROOT / "engine" / "render_sandbox_char.py"
TMP_DIR     = V4_ROOT / "_tmp_sandbox_frames"
DEST_DIR    = Path(r"C:\Users\theho\OneDrive\Desktop\ffdt\fft_unity\bin\Sprites")

SANDBOX_CLIPS = [
    ("CombatIdle", 6),
    ("Run",        8),
    ("Attack",     8),
    ("Casting",    6),
    ("HitLight",   4),
    ("Dead",       1),
]


def stitch_char(cid):
    src_dir = TMP_DIR / cid
    out_dir = DEST_DIR / cid
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for cname, nframes in SANDBOX_CLIPS:
        for seq in range(1, 9):
            imgs = []
            for fi in range(nframes):
                fp = src_dir / f"{cname}_Seq{seq}_f{fi:02d}.png"
                if fp.exists():
                    imgs.append(Image.open(fp).convert("RGBA"))
            if not imgs:
                continue
            fw, fh = imgs[0].size
            strip = Image.new("RGBA", (fw * len(imgs), fh), (0, 0, 0, 0))
            for i, im in enumerate(imgs):
                strip.paste(im, (i * fw, 0))
                im.close()
            strip.save(out_dir / f"{cname}_Seq{seq}.png", format="PNG", optimize=True)
            count += 1
    shutil.rmtree(src_dir, ignore_errors=True)
    return count


def process_one(cid):
    t0 = time.time()
    glb = STUDIO_DIR / f"{cid}_studio.glb"
    r = subprocess.run([
        BLENDER_EXE, "--background", "--factory-startup", "--python", str(WORKER_PY), "--",
        "--glb", str(glb), "--char_id", cid, "--tmp_frames_dir", str(TMP_DIR),
        "--frame_size", "256", "--elevation_deg", "24.0"
    ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=360)
    if r.returncode != 0:
        return (cid, False, r.stderr[-400:])
    strips = stitch_char(cid)
    return (cid, True, f"{strips} strips in {time.time()-t0:.1f}s")


def main():
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    chars = sorted([p.name.replace("_studio.glb", "") for p in STUDIO_DIR.glob("*_studio.glb")])
    print(f"Exportando sprites 8-dir x 6 acoes para {len(chars)} personagens -> {DEST_DIR}")
    t_all = time.time()
    ok = 0
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(process_one, c): c for c in chars}
        for fut in as_completed(futs):
            cid, success, msg = fut.result()
            print(f"  [{'OK' if success else 'FAIL'}] {cid:30s} -> {msg}", flush=True)
            if success:
                ok += 1

    shutil.rmtree(TMP_DIR, ignore_errors=True)
    meta = {
        "frame_size": 256,
        "clips": {c: n for c, n in SANDBOX_CLIPS},
        "characters": chars,
    }
    (DEST_DIR / "sprites_manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\n=== CONCLUIDO: {ok}/{len(chars)} personagens em {time.time()-t_all:.1f}s ===")
    if ok != len(chars):
        sys.exit(1)


if __name__ == "__main__":
    main()
