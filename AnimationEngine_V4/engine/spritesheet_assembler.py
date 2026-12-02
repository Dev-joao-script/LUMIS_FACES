# -*- coding: utf-8 -*-
"""
SFNL Motor V4 — Spritesheet Assembler & Visual Audit Contact Sheet Builder (Pillow RGBA)

1. Assembles horizontal transparent PNG RGBA spritesheets (e.g. 8192x1024 for 8 frames @ 1024x1024)
   and transparent animated WebP previews from Blender GPU rendered frames.
2. Assembles labeled 4-angle (Front | Diagonal | Profile | Back) visual audit contact sheets
   for inspecting clipping, foot contact, hands, clothing, and balance.
"""

import os
import sys
import json
import argparse
from PIL import Image, ImageDraw


def assemble_audit_sheets(audit_dir):
    manifest_p = os.path.join(audit_dir, "audit_manifest.json")
    if not os.path.exists(manifest_p):
        raise FileNotFoundError(manifest_p)
    man = json.load(open(manifest_p, "r", encoding="utf-8"))
    char_id = man["character_id"]
    out_sheets = []

    angles = ["Front", "Diag", "Side", "Back"]
    for cname, rows in man["clips_rendered"].items():
        if not rows:
            continue
        # Sample tile size
        sample_p = next(iter(rows[0]["views"].values()))
        with Image.open(sample_p) as im0:
            tw, th = im0.size
        hdr = 28
        n_rows = len(rows)
        n_cols = len(angles)
        sheet = Image.new("RGBA", (n_cols * tw, n_rows * (th + hdr)), (34, 38, 46, 255))
        draw = ImageDraw.Draw(sheet)

        for ri, row in enumerate(rows):
            u = row["phase"]
            y0 = ri * (th + hdr)
            for ci, ang in enumerate(angles):
                x0 = ci * tw
                draw.rectangle([x0, y0, x0 + tw - 1, y0 + hdr - 1], fill=(24, 27, 34, 255))
                draw.text((x0 + 8, y0 + 7), f"{cname} u={u:.2f} | {ang}", fill=(235, 240, 250, 255))
                fp = row["views"].get(ang)
                if fp and os.path.exists(fp):
                    with Image.open(fp) as tile:
                        tile_rgba = tile.convert("RGBA")
                        sheet.alpha_composite(tile_rgba, (x0, y0 + hdr))

        out_p = os.path.join(audit_dir, f"AUDIT_4ANGLES_{char_id}_{cname}.png")
        sheet.convert("RGB").save(out_p, quality=92)
        out_sheets.append(out_p)
        print(f"[SFNL Assemble] Audit sheet: {out_p}")
    return out_sheets


def assemble_spritesheets(clip_dir, keep_frames=False):
    meta_p = os.path.join(clip_dir, "render_meta.json")
    if not os.path.exists(meta_p):
        raise FileNotFoundError(meta_p)
    meta = json.load(open(meta_p, "r", encoding="utf-8"))

    dur_ms = int(round((meta["duration_sec"] * 1000.0) / max(1, len(meta["frame_times_sec"]))))
    dur_ms = max(40, dur_ms)

    sheets_out = []
    for d in meta["directions"]:
        frame_paths = d["frames"]
        if not frame_paths:
            continue
        imgs = [Image.open(p).convert("RGBA") for p in frame_paths]
        fw, fh = imgs[0].size
        n = len(imgs)
        sheet = Image.new("RGBA", (fw * n, fh), (0, 0, 0, 0))
        for i, im in enumerate(imgs):
            sheet.paste(im, (i * fw, 0))

        sheet_p = os.path.join(clip_dir, d["sheet_filename"])
        sheet.save(sheet_p, format="PNG")

        # Transparent animated WebP preview (512x512 for crisp lightweight review)
        webp_frames = [im.resize((512, 512), Image.Resampling.LANCZOS) for im in imgs]
        webp_p = os.path.join(clip_dir, d["webp_filename"])
        webp_frames[0].save(
            webp_p, format="WEBP", save_all=True, append_images=webp_frames[1:],
            duration=dur_ms, loop=0, lossless=False, quality=85, background=(0, 0, 0, 0), disposal=2
        )
        for im in imgs:
            im.close()
        for im in webp_frames:
            im.close()
        sheets_out.append({"seq": d["seq"], "sheet": sheet_p, "webp": webp_p, "size": [fw * n, fh]})
        print(f"[SFNL Assemble] {d['sheet_filename']} ({fw*n}x{fh} RGBA) + {d['webp_filename']}")

    # Write SFNL manifest.json
    manifest = {
        "clip": meta["clip"],
        "sfnl_condition": meta["sfnl_condition"],
        "sfnl_action_id": meta["sfnl_action_id"],
        "duration_sec": meta["duration_sec"],
        "loop": meta["loop"],
        "frame_duration_ms": dur_ms,
        "frame_times_sec": meta["frame_times_sec"],
        "events": meta["events"],
        "transparency": "RGBA 32-bit - background alpha 0",
        "sheets": sheets_out,
    }
    with open(os.path.join(clip_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    return sheets_out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["audit", "spritesheet"], required=True)
    p.add_argument("--dir", required=True)
    args = p.parse_args()
    if args.mode == "audit":
        assemble_audit_sheets(args.dir)
    else:
        assemble_spritesheets(args.dir)


if __name__ == "__main__":
    main()
