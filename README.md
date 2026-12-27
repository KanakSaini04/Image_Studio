# Image Studio

**Image Studio** is a lightweight, 100% offline local web application for generating images on your Windows PC using **Z-Image-Turbo (GGUF)** via `stable-diffusion.cpp` (`sd-cli.exe`), controllable from both your PC and your phone.

## Features

- **100% Offline & Local:** Runs completely on your machine (GPU/CUDA with CPU offload). No cloud API keys or internet needed during generation.
- **Exact Raw Prompting:** Sends your prompt verbatim to `sd-cli.exe` with zero hidden prefixes, suffixes, or auto-rewriting.
- **PC + Phone Web UI:** Responsive dark UI accessible from any browser on your PC or phone.
- **Live IP Detection (`get_phone_url.py`):** Automatically finds your PC's active IPv4 address(es) (Wi-Fi, Ethernet, Mobile Hotspot, USB tethering) and lists clickable/copyable phone URLs right on the dashboard.
- **Real-Time Timer & Cancel:** Live elapsed timer (`Generating... 0s, 1s...`) and a **Generate ↔ Cancel** toggle button that cleanly terminates the running `sd-cli.exe` process.
- **Required File Naming & Gallery:** Enforces a safe output filename and shows all generated images in a built-in gallery (`Output/`).
- **Windowless Launcher:** `Start_Image_Studio.vbs` starts the server silently with no flashing console window.

## Project Structure

```text
Image_Studio/
├── dashboard.py              # Local HTTP server & PC/Phone web dashboard (port 8090)
├── get_phone_url.py          # Auto-detects active IPv4 address(es) for phone access
├── Start_Image_Studio.vbs    # Silent Windows launcher (no black console window)
├── dashboard.ico             # Custom app icon for desktop shortcut
├── requirements.txt          # Python dependency & external model notes
├── README.md                 # Project documentation
├── .gitignore                # Excludes large models, binaries, and outputs
├── Output/                   # Generated PNG images (git-ignored)
└── engine/
    ├── generate_image.py     # Standalone CLI wrapper around sd-cli.exe
    ├── sd_cpp/               # stable-diffusion.cpp CUDA binaries (git-ignored)
    └── models/
        └── z_image/          # Z-Image-Turbo GGUF models (git-ignored)
```

## Requirements

- **OS:** Windows 10 / 11
- **Python:** Python 3.10+ (core server uses **only the Python standard library**)
- **Optional Python Package:** `Pillow>=10.0.0` (only needed to regenerate `dashboard.ico`)
- **GPU (Recommended):** NVIDIA CUDA GPU (tested on RTX 2050 4 GB VRAM with `--offload-to-cpu --clip-on-cpu --vae-tiling`)
- **Engine Binary:** `sd-cli.exe` (and required DLLs) placed inside `engine/sd_cpp/`
- **Models:** Placed inside `engine/models/z_image/`:
  - `z_image_turbo-Q3_K.gguf`
  - `Qwen3-4B-Instruct-2507-Q4_K_M.gguf`
  - `ae.safetensors`

## Quick Start

### 1. Start the Dashboard
- **Double-click** `Start_Image_Studio.vbs` (or your `Image Studio.lnk` shortcut), **OR**
- Run from terminal:
  ```powershell
  python dashboard.py
  ```

### 2. Open on PC
```text
http://localhost:8090
```

### 3. Open on Phone
The dashboard automatically displays your active phone URL(s) in the **Phone Access** bar (with a one-click **Copy** button).  
You can also find them anytime from the terminal:
```powershell
python get_phone_url.py
```
For JSON output:
```powershell
python get_phone_url.py --json
```

> **Windows Firewall (one-time, if phone cannot connect):**  
> Run PowerShell as **Administrator**:
> ```powershell
> netsh advfirewall firewall add rule name="Image Studio 8090" dir=in action=allow protocol=TCP localport=8090
> ```

### 4. Generate via CLI (Optional)
```powershell
python engine/generate_image.py --prompt "a quiet mountain lake at sunrise" --format 9:16 --steps 8 --output Output/lake.png
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Web dashboard HTML |
| `GET` | `/api/network` | Returns detected active IPv4 addresses and phone URLs |
| `GET` | `/api/images` | Lists generated image filenames in `Output/` |
| `GET` | `/api/image?file=<name>` | Serves a generated image file from `Output/` |
| `POST` | `/api/generate` | Generates an image (`{prompt, format, steps, name}`) |
| `POST` | `/api/cancel` | Cancels the active generation process |

## Supported Formats

- `9:16` — `576×1024` (default)
- `16:9` — `1024×576`
- `1:1` — `768×768`

## Documentation

- **[User Manual](docs/MANUAL.md)** — Setup, PC/phone connection, CLI flags, and troubleshooting.
- **[SRS](docs/SRS.md)** — Software Requirements Specification (functional & non-functional).
- **[Architecture](docs/ARCHITECTURE.md)** — Component design, flow diagram, and security notes.
- **[API Reference](docs/API.md)** — Full JSON endpoint schemas and status codes.
- **[Changelog](docs/CHANGELOG.md)** — Version history.
- **[Contributing](CONTRIBUTING.md)** — Coding and git hygiene guidelines.
- **[License](LICENSE)** — MIT License.

## Tested Hardware Profile

- **GPU:** NVIDIA GeForce RTX 2050 (4 GB VRAM) with CUDA backend (`--offload-to-cpu --clip-on-cpu --vae-tiling --vae-conv-direct`)
- **Typical Speed:** ~45s per `576×1024` image at `8` steps (offline)

## Notes

- Large binaries (`engine/sd_cpp/`), model weights (`engine/models/`), and generated images (`Output/*.png`) are excluded by `.gitignore` so the repository stays fast and clean.
- Default port is `8090` (change `PORT` in `dashboard.py` and `DEFAULT_PORT` in `get_phone_url.py` if needed).
