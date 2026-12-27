#!/usr/bin/env python3
"""
Image_Studio — Standalone PC + Phone offline image generator dashboard.
Location: C:\\Image_Studio\\dashboard.py
"""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from get_phone_url import get_phone_urls

ROOT = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Paper_cut\.venv\Scripts\python.exe")
if not PYTHON.exists():
    PYTHON = Path(sys.executable)

GEN_SCRIPT = ROOT / "engine" / "generate_image.py"
OUT_DIR = ROOT / "Output"

PORT = 8090
PROC_LOCK = threading.Lock()
CURRENT_PROC: subprocess.Popen | None = None
CANCEL_FLAG = False

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Image Studio</title>
<style>
  :root { --bg:#121417; --card:#1b1f24; --border:#2b313a; --text:#eef1f4; --muted:#9aa4b2; --accent:#2563eb; --ok:#22c55e; --err:#ef4444; }
  * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
  body { margin: 0; background: var(--bg); color: var(--text); padding: 20px; }
  .wrap { max-width: 900px; margin: 0 auto; }
  h1 { font-size: 20px; margin: 0 0 14px; }
  .panel { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; }
  label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 6px; }
  textarea { width: 100%; min-height: 110px; background: #0f1115; color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 10px; font-size: 14px; resize: vertical; }
  .row { display: flex; gap: 12px; margin: 12px 0; flex-wrap: wrap; align-items: end; }
  .row > div { flex: 1; min-width: 120px; }
  select, input[type=number], input[type=text] { width: 100%; background: #0f1115; color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 14px; }
  button.go { background: var(--accent); color: #fff; border: none; border-radius: 8px; padding: 10px 20px; font-size: 14px; font-weight: 600; cursor: pointer; }
  button.go:disabled { opacity: 0.45; cursor: not-allowed; }
  .status { margin-top: 12px; font-size: 13px; color: var(--muted); }
  .status.ok { color: var(--ok); }
  .status.err { color: var(--err); }
  .preview { margin-top: 16px; text-align: center; }
  .preview img { max-width: 100%; max-height: 600px; border-radius: 8px; border: 1px solid var(--border); }
  .path { font-family: monospace; font-size: 12px; color: var(--muted); margin-top: 8px; word-break: break-all; }
  .gallery-hdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; }
  .gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(140px,1fr)); gap:10px; }
  .gallery a { text-decoration:none; color:var(--muted); font-size:11px; text-align:center; }
  .gallery img { width:100%; height:180px; object-fit:cover; border-radius:8px; border:1px solid var(--border); }
</style>
</head>
<body>
<div class="wrap">
  <h1>Image Studio</h1>
  <div class="panel" style="padding:12px 16px;margin-bottom:12px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;">
    <div id="netInfo" style="font-size:13px;color:var(--muted);">Detecting phone URL...</div>
    <button class="go" onclick="loadNetwork()" style="padding:5px 12px;font-size:12px;">Refresh IP</button>
  </div>
  <div class="panel">
    <label for="prompt">Prompt (exact raw prompt)</label>
    <textarea id="prompt" placeholder="Type your prompt here..."></textarea>
    <div class="row">
      <div>
        <label for="format">Size</label>
        <select id="format">
          <option value="9:16">9:16 (576×1024)</option>
          <option value="16:9">16:9 (1024×576)</option>
          <option value="1:1">1:1 (768×768)</option>
        </select>
      </div>
      <div>
        <label for="steps">Steps</label>
        <input id="steps" type="number" value="8" min="4" max="20" />
      </div>
      <div>
        <label for="name">File name (required)</label>
        <input id="name" type="text" placeholder="e.g. jungle" oninput="updateGenBtn()" />
      </div>
      <div style="flex:0;">
        <button id="genBtn" class="go" onclick="generate()" disabled>Generate</button>
      </div>
    </div>
    <div id="status" class="status">Ready.</div>
    <div id="preview" class="preview"></div>
    <hr style="border:none;border-top:1px solid var(--border);margin:20px 0 14px;" />
    <div class="gallery-hdr">
      <span style="font-size:13px;color:var(--muted);">Saved Images (<code>Image_Studio\Output</code>)</span>
      <button class="go" onclick="loadGallery()" style="padding:5px 12px;font-size:12px;">Refresh</button>
    </div>
    <div id="gallery" class="gallery"></div>
  </div>
</div>

<script>
let isGenerating = false;
let currentAbort = null;

function updateGenBtn() {
  const btn = document.getElementById('genBtn');
  if (isGenerating) {
    btn.disabled = false;
    btn.textContent = 'Cancel';
    btn.style.background = 'var(--err)';
    return;
  }
  btn.textContent = 'Generate';
  btn.style.background = 'var(--accent)';
  const name = document.getElementById('name').value.trim();
  btn.disabled = !name;
}

async function generate() {
  const st = document.getElementById('status');
  if (isGenerating) {
    st.className = 'status';
    st.textContent = 'Canceling...';
    if (currentAbort) currentAbort.abort();
    try { await fetch('/api/cancel', { method: 'POST' }); } catch (_) {}
    return;
  }

  const prompt = document.getElementById('prompt').value.trim();
  const name = document.getElementById('name').value.trim();
  if (!prompt || !name) return;
  const format = document.getElementById('format').value;
  const steps = parseInt(document.getElementById('steps').value, 10) || 8;
  const prev = document.getElementById('preview');

  isGenerating = true;
  currentAbort = new AbortController();
  updateGenBtn();

  st.className = 'status';
  const startedAt = Date.now();
  st.textContent = 'Generating... 0s';
  const timer = setInterval(() => {
    const sec = Math.floor((Date.now() - startedAt) / 1000);
    st.textContent = `Generating... ${sec}s`;
  }, 500);
  prev.innerHTML = '';

  try {
    const r = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt, format, steps, name }),
      signal: currentAbort.signal
    });
    const d = await r.json();
    if (d.canceled) {
      st.className = 'status';
      st.textContent = 'Canceled.';
      return;
    }
    if (!r.ok || !d.ok) throw new Error(d.error || 'Failed');
    clearInterval(timer);
    st.className = 'status ok';
    st.textContent = `Done in ${d.elapsed}s`;
    const url = '/api/image?file=' + encodeURIComponent(d.filename) + '&t=' + Date.now();
    prev.innerHTML = `<img src="${url}" /><div class="path">${d.path}</div>`;
    loadGallery();
  } catch (e) {
    clearInterval(timer);
    if (e.name === 'AbortError') {
      st.className = 'status';
      st.textContent = 'Canceled.';
    } else {
      st.className = 'status err';
      st.textContent = 'Error: ' + e.message;
    }
  } finally {
    clearInterval(timer);
    isGenerating = false;
    currentAbort = null;
    updateGenBtn();
  }
}

async function loadGallery() {
  const g = document.getElementById('gallery');
  try {
    const r = await fetch('/api/images');
    const d = await r.json();
    if (!d.files.length) {
      g.innerHTML = '<span style="font-size:13px;color:var(--muted);">No images yet.</span>';
      return;
    }
    g.innerHTML = d.files.map(f => {
      const url = '/api/image?file=' + encodeURIComponent(f);
      return `<a href="${url}" target="_blank"><img src="${url}" /><div style="margin-top:4px;word-break:break-all;">${f}</div></a>`;
    }).join('');
  } catch (e) {
    g.innerHTML = `<span style="color:var(--err);font-size:13px;">Error: ${e.message}</span>`;
  }
}

async function loadNetwork() {
  const el = document.getElementById('netInfo');
  try {
    const r = await fetch('/api/network');
    const d = await r.json();
    if (!d.urls || !d.urls.length) {
      el.textContent = 'No active network IP found.';
      return;
    }
    el.innerHTML = '<strong>Phone:</strong> ' + d.urls.map(u => {
      const tag = u.primary ? ' (primary)' : '';
      return `<code style="color:var(--text);background:#0f1115;padding:2px 6px;border-radius:4px;border:1px solid var(--border);">${u.url}</code> <span style="font-size:11px;">[${u.name}${tag}]</span> <button onclick="navigator.clipboard.writeText('${u.url}')" style="background:#2b313a;color:#eef1f4;border:none;border-radius:4px;padding:2px 7px;font-size:11px;cursor:pointer;">Copy</button>`;
    }).join(' &nbsp;|&nbsp; ');
  } catch (e) {
    el.textContent = 'IP check error: ' + e.message;
  }
}

loadNetwork();
loadGallery();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        print(f"[Image Studio] {self.address_string()} - {fmt % args}")

    def _send_json(self, code: int, data: dict) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/network":
            self._send_json(200, {"port": PORT, "urls": get_phone_urls(PORT)})
            return

        if parsed.path == "/api/images":
            files: list[str] = []
            if OUT_DIR.exists():
                imgs = [p for p in OUT_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
                imgs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
                files = [p.name for p in imgs]
            self._send_json(200, {"files": files})
            return

        if parsed.path == "/api/image":
            name = parse_qs(parsed.query).get("file", [""])[0]
            target = (OUT_DIR / Path(name).name).resolve()
            if not target.exists() or target.parent != OUT_DIR.resolve():
                self.send_error(404)
                return
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        self.send_error(404)

    def do_POST(self) -> None:
        global CURRENT_PROC, CANCEL_FLAG
        if self.path == "/api/cancel":
            with PROC_LOCK:
                CANCEL_FLAG = True
                proc = CURRENT_PROC
            if proc is not None and proc.poll() is None:
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
            self._send_json(200, {"ok": True, "canceled": True})
            return

        if self.path != "/api/generate":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        prompt = str(payload.get("prompt", "")).strip()
        fmt = str(payload.get("format", "9:16"))
        if fmt not in {"9:16", "16:9", "1:1"}:
            fmt = "9:16"
        steps = max(4, min(20, int(payload.get("steps", 8))))
        raw_name = str(payload.get("name", "")).strip()
        if not raw_name:
            self._send_json(400, {"ok": False, "error": "File name is required"})
            return
        safe = "".join(c for c in raw_name if c.isalnum() or c in "-_")
        if not safe:
            self._send_json(400, {"ok": False, "error": "Invalid file name"})
            return
        if not prompt:
            self._send_json(400, {"ok": False, "error": "Empty prompt"})
            return

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out_path = OUT_DIR / f"{safe}.png"

        t0 = time.perf_counter()
        cmd = [
            str(PYTHON),
            str(GEN_SCRIPT),
            "--prompt", prompt,
            "--output", str(out_path),
            "--format", fmt,
            "--steps", str(steps),
        ]
        with PROC_LOCK:
            CANCEL_FLAG = False
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            CURRENT_PROC = proc
        stdout, stderr = proc.communicate()
        with PROC_LOCK:
            was_canceled = CANCEL_FLAG
            if CURRENT_PROC is proc:
                CURRENT_PROC = None
        elapsed = round(time.perf_counter() - t0, 1)
        if was_canceled:
            self._send_json(200, {"ok": False, "canceled": True})
            return
        if proc.returncode != 0 or not out_path.exists():
            err = (stderr or stdout or "Generation failed")[-400:]
            self._send_json(500, {"ok": False, "error": err})
            return

        self._send_json(200, {
            "ok": True,
            "filename": out_path.name,
            "path": str(out_path),
            "elapsed": elapsed,
        })


def main() -> None:
    urls = get_phone_urls(PORT)
    print(f"PC URL:    http://localhost:{PORT}")
    for u in urls:
        tag = " (primary)" if u["primary"] else ""
        print(f"Phone URL [{u['name']}]{tag}: {u['url']}")
    if not urls:
        print("Phone URL: No active network IPv4 found.")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
