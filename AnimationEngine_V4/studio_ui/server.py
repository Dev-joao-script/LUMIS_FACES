# -*- coding: utf-8 -*-
"""
SFNL Motor de Corpo Inteiro V4 — Local Interactive 3D Animation Studio Server

100% local, zero paid APIs, powered by Python + FastAPI + Three.js WebGL + Blender 4.2 GPU (RTX).
Features:
- Real-time 60 FPS playback of all 13+ V4 clips (skinning + 4 morph targets)
- Playback speed control (0.1x slow-motion to 2.0x) & phase scrubbing
- 8-angle orthographic/perspective snap camera + elevation control
- Live SkeletonHelper & editable 17-joint perfil.json inspector
- 1-click GPU PNG RGBA 1024x1024 8-direction spritesheet exporter (SFNL naming)
"""

import os
import sys
import json
import time
import shutil
import subprocess
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote

V4_ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = Path(__file__).resolve().parent
CHARS_DIR = V4_ROOT / "characters"
STUDIO_GLBS_DIR = V4_ROOT / "studio_glbs"
ENGINE_DIR = V4_ROOT / "engine"
EXPORT_DIR = V4_ROOT / "exported_spritesheets"

BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"
PY310_EXE = sys.executable


def list_characters():
    chars = []
    if CHARS_DIR.exists():
        for d in sorted(CHARS_DIR.iterdir()):
            if not d.is_dir():
                continue
            cid = d.name
            prof_p = d / "perfil.json"
            val_p = d / "validacao.json"
            s_glb = STUDIO_GLBS_DIR / f"{cid}_studio.glb"
            orig_glb = d / "personagem.glb"
            if not prof_p.exists():
                continue
            prof = json.loads(prof_p.read_text(encoding="utf-8"))
            val = json.loads(val_p.read_text(encoding="utf-8")) if val_p.exists() else {}
            chars.append({
                "id": cid,
                "has_studio_glb": s_glb.exists(),
                "studio_glb_mb": round(s_glb.stat().st_size / 1e6, 2) if s_glb.exists() else None,
                "full_glb_mb": round(orig_glb.stat().st_size / 1e6, 2) if orig_glb.exists() else None,
                "clips": [c["name"] for c in val.get("clips", [])] if val else [],
                "profile": prof,
            })
    return chars


class StudioHandler(BaseHTTPRequestHandler):
    def _send_json(self, obj, code=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, path, mime):
        data = Path(path).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        sys.stdout.write(f"[Studio] {fmt % args}\n")
        sys.stdout.flush()

    def do_GET(self):
        parsed = urlparse(self.path)
        p = unquote(parsed.path)

        if p in ("/", "/index.html"):
            return self._send_file(STUDIO_DIR / "index.html", "text/html; charset=utf-8")

        if p == "/api/characters":
            return self._send_json({"characters": list_characters()})

        if p.startswith("/api/glb/"):
            cid = p.split("/api/glb/", 1)[1].strip("/")
            s_glb = STUDIO_GLBS_DIR / f"{cid}_studio.glb"
            if s_glb.exists():
                return self._send_file(s_glb, "model/gltf-binary")
            return self._send_json({"error": f"Studio GLB not found for {cid}"}, 404)

        if p.startswith("/api/profile/"):
            cid = p.split("/api/profile/", 1)[1].strip("/")
            prof_p = CHARS_DIR / cid / "perfil.json"
            if prof_p.exists():
                return self._send_json(json.loads(prof_p.read_text(encoding="utf-8")))
            return self._send_json({"error": "Profile not found"}, 404)

        self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        p = unquote(parsed.path)
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

        if p.startswith("/api/profile/"):
            cid = p.split("/api/profile/", 1)[1].strip("/")
            prof_p = CHARS_DIR / cid / "perfil.json"
            if not prof_p.exists():
                return self._send_json({"error": "Profile not found"}, 404)
            # Backup previous perfil.json before saving
            bak_p = CHARS_DIR / cid / "perfil.json.bak"
            if not bak_p.exists():
                shutil.copy2(prof_p, bak_p)
            prof_p.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")
            return self._send_json({"ok": True, "saved": str(prof_p)})

        if p == "/api/rebake":
            cid = body.get("char_id")
            if not cid:
                return self._send_json({"error": "char_id required"}, 400)
            src_dir = CHARS_DIR / cid
            tmp_out = V4_ROOT / "_rebake_tmp" / cid
            if tmp_out.exists():
                shutil.rmtree(tmp_out)
            t0 = time.time()
            r1 = subprocess.run(
                [PY310_EXE, str(ENGINE_DIR / "expand_glb.py"), str(src_dir), str(tmp_out), "--replace"],
                cwd=str(ENGINE_DIR), capture_output=True, text=True, timeout=300
            )
            if r1.returncode != 0:
                return self._send_json({"ok": False, "error": r1.stderr or r1.stdout}, 500)
            # Refresh Studio GLB from newly rebaked GLB
            r2 = subprocess.run(
                [BLENDER_EXE, "--background", "--factory-startup", "--python", str(ENGINE_DIR / "blender_v4_renderer.py"),
                 "--", "--glb", str(tmp_out / "personagem.glb"), "--char_id", cid,
                 "--out_dir", str(STUDIO_GLBS_DIR), "--mode", "preview_glb", "--preview_faces", "90000"],
                capture_output=True, text=True, timeout=300
            )
            if r2.returncode != 0:
                return self._send_json({"ok": False, "error": r2.stderr[-1000:]}, 500)
            # Copy validated rebaked files cleanly
            shutil.copy2(tmp_out / "personagem.glb", src_dir / "personagem.glb")
            shutil.copy2(tmp_out / "validacao.json", src_dir / "validacao.json")
            return self._send_json({"ok": True, "elapsed_sec": round(time.time() - t0, 1)})

        if p == "/api/export_spritesheet":
            cid = body.get("char_id")
            clip = body.get("clip", "CombatIdle")
            cond = body.get("condition", "CPA")
            frame_size = int(body.get("frame_size", 1024))
            num_frames = int(body.get("num_frames", 8))
            elev = float(body.get("elevation_deg", 20.0))
            dirs = str(body.get("directions", "1,2,3,4,5,6,7,8"))

            s_glb = STUDIO_GLBS_DIR / f"{cid}_studio.glb"
            glb_use = s_glb if s_glb.exists() else (CHARS_DIR / cid / "personagem.glb")
            if not glb_use.exists():
                return self._send_json({"ok": False, "error": f"GLB not found for {cid}"}, 404)

            EXPORT_DIR.mkdir(parents=True, exist_ok=True)
            t0 = time.time()
            r1 = subprocess.run([
                BLENDER_EXE, "--background", "--factory-startup",
                "--python", str(ENGINE_DIR / "blender_v4_renderer.py"), "--",
                "--glb", str(glb_use),
                "--char_id", cid,
                "--out_dir", str(EXPORT_DIR),
                "--mode", "spritesheet",
                "--clips", clip,
                "--condition", cond,
                "--frame_size", str(frame_size),
                "--num_frames", str(num_frames),
                "--elevation_deg", str(elev),
                "--directions", dirs,
                "--preview_faces", "90000",
            ], capture_output=True, text=True, timeout=600)
            if r1.returncode != 0:
                return self._send_json({"ok": False, "error": r1.stderr[-1500:] or r1.stdout[-1500:]}, 500)

            clip_dir = EXPORT_DIR / cid / clip
            r2 = subprocess.run([
                PY310_EXE, str(ENGINE_DIR / "spritesheet_assembler.py"),
                "--mode", "spritesheet", "--dir", str(clip_dir)
            ], capture_output=True, text=True, timeout=180)
            if r2.returncode != 0:
                return self._send_json({"ok": False, "error": r2.stderr[-1000:]}, 500)

            return self._send_json({
                "ok": True,
                "elapsed_sec": round(time.time() - t0, 1),
                "output_dir": str(clip_dir),
                "manifest": json.loads((clip_dir / "manifest.json").read_text(encoding="utf-8")),
            })

        self._send_json({"error": "Not found"}, 404)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    srv = HTTPServer(("127.0.0.1", port), StudioHandler)
    print(f"===================================================================")
    print(f"  SFNL ANIMATION STUDIO V4 (LOCAL GPU / ZERO API PAGA)")
    print(f"  Abra no navegador: http://127.0.0.1:{port}")
    print(f"===================================================================")
    sys.stdout.flush()
    srv.serve_forever()


if __name__ == "__main__":
    main()
