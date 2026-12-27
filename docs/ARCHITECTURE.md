# System Architecture

High-level technical design of **Image Studio**.

## 1. Component Overview

```mermaid
flowchart LR
    PC["PC Browser"] -->|HTTP :8090| Server["dashboard.py\n(ThreadingHTTPServer)"]
    Phone["Phone Browser"] -->|HTTP :8090| Server
    Server --> Net["get_phone_url.py\n(IPv4 Detector)"]
    Server --> Gen["engine/generate_image.py\n(CLI Wrapper)"]
    Gen --> SD["engine/sd_cpp/sd-cli.exe\n(CUDA + CPU Offload)"]
    SD --> Models["engine/models/z_image/\n(GGUF + VAE)"]
    SD --> Out["Output/*.png"]
    Server --> Out
```

## 2. Module Responsibilities

| File | Responsibility |
|------|----------------|
| `dashboard.py` | Serves the single-page web UI and REST-like JSON API on `0.0.0.0:8090`. Tracks the active `subprocess.Popen` handle for cancellation. |
| `get_phone_url.py` | Finds reachable local IPv4 addresses via OS routing table probe (`UDP` socket) + `ipconfig` parsing on Windows. No external packages or hardcoded IPs. |
| `engine/generate_image.py` | Validates model files, locates `sd-cli.exe`, injects DLL paths into `PATH`, and executes raw prompt inference. |
| `Start_Image_Studio.vbs` | Launches `dashboard.py` silently (`WScript.Shell.Run ..., 0, False`) and opens the browser. |

## 3. Generation & Cancellation Flow

1. User submits `{prompt, format, steps, name}` to `POST /api/generate`.
2. `dashboard.py` validates non-empty prompt and sanitizes `name` (`alnum`, `-`, `_`).
3. Server spawns `engine/generate_image.py` via `subprocess.Popen` under `PROC_LOCK` and records `CURRENT_PROC`.
4. Client starts a 500 ms interval timer showing `Generating... Ns` and switches the button to red **Cancel**.
5. On **Cancel**, client aborts the fetch and calls `POST /api/cancel`.
6. Server sets `CANCEL_FLAG = True` and terminates the entire child tree (`taskkill /F /T /PID <pid>`) so `sd-cli.exe` stops immediately and frees VRAM.
7. On normal completion, `Output/<name>.png` is returned to the client and the gallery refreshes.

## 4. Network Detection Flow

1. `_primary_route_ip()` asks the OS routing table which outbound IPv4 is active (no packets sent).
2. `_windows_adapters()` parses `ipconfig` to discover all active adapter IPv4 addresses (Wi-Fi, Ethernet, Hotspot, USB).
3. Loopback (`127.x`) and link-local (`169.254.x`) addresses are filtered out.
4. Results are deduplicated, tagged with `primary: true/false`, and sorted with the primary adapter first.

## 5. Security & Safety Notes

- **Path Traversal Protection:** `/api/image` uses `Path(name).name` and verifies `target.parent == OUT_DIR.resolve()`.
- **Filename Sanitization:** `/api/generate` strips all characters outside `a-zA-Z0-9-_`.
- **LAN-Only Design:** No authentication layer is included; intended strictly for trusted local networks.
