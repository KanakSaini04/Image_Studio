# Image Studio — User Manual

Complete step-by-step guide for installing, running, and troubleshooting **Image Studio** on your Windows PC and phone.

## 1. Before You Start (Prerequisites)

- **Operating System:** Windows 10 or 11 (64-bit)
- **Python:** Python 3.10 or newer (`python --version`)
  - No `pip install` packages are required to run the server or generator.
  - Optional: `pip install Pillow` only if you want to regenerate `dashboard.ico`.
- **GPU (Recommended):** NVIDIA GPU with CUDA support.
  - Tested on **NVIDIA GeForce RTX 2050 (4 GB VRAM)** with CPU offload flags enabled (`--offload-to-cpu --clip-on-cpu --vae-tiling --vae-conv-direct`).

## 2. Folder Setup (Engine & Models)

Because the engine binaries and model weights are large, they are excluded from Git. Place them locally like this:

```text
C:\Image_Studio\
└── engine\
    ├── generate_image.py
    ├── sd_cpp\
    │   ├── sd-cli.exe
    │   └── (required CUDA/ggml DLL files)
    └── models\
        └── z_image\
            ├── z_image_turbo-Q3_K.gguf
            ├── Qwen3-4B-Instruct-2507-Q4_K_M.gguf
            └── ae.safetensors
```

> **Note:** On startup, `generate_image.py` checks that all three model files exist and are larger than 1 MB before calling `sd-cli.exe`.

## 3. Starting & Stopping Image Studio

### Option A — Silent Desktop Shortcut (Recommended)
1. Double-click `Image Studio.lnk` (or `Start_Image_Studio.vbs`).
2. No black console window stays open.
3. Your default browser opens to `localhost:8090`.

### Option B — Terminal Mode (For Logs & Debugging)
```powershell
cd C:\Image_Studio
python dashboard.py
```
- Press `Ctrl + C` in the terminal to stop the server.

### Stopping a Background Server (Started via VBS/Shortcut)
If you started via `Start_Image_Studio.vbs`, close the Python process using Task Manager (`python.exe` / `pythonw.exe`) or PowerShell:
```powershell
Get-Process python* | Stop-Process
```

## 4. Generating Images (Web Dashboard)

1. **Prompt:** Type your exact prompt. Image Studio passes it **verbatim** to `sd-cli.exe` — no hidden style prefixes, suffixes, or auto-rewriting.
2. **Size:** Choose one of the built-in aspect ratios:
   - `9:16` (`576×1024`) — vertical / mobile wallpaper
   - `16:9` (`1024×576`) — landscape / desktop
   - `1:1` (`768×768`) — square
3. **Steps:** Default is `8` (allowed range: `4`–`20`). Higher steps take longer.
4. **File name (required):** Enter a name (letters, numbers, `-`, `_`). The **Generate** button stays disabled until a valid name is entered. Images save to `C:\Image_Studio\Output\<name>.png`.
5. **Generate / Cancel:**
   - Click **Generate** to start. A live timer (`Generating... 0s, 1s...`) shows real elapsed time.
   - While running, the button turns red and changes to **Cancel**.
   - Click **Cancel** to immediately stop the active `sd-cli.exe` process; the button returns to **Generate**.
6. **Saved Images Gallery:**
   - Every finished image appears below the preview and in `Output\`.
   - Click any thumbnail to open it full-size, or click **Refresh** to reload the list.

## 5. Connecting Your Phone

Image Studio automatically detects your PC's active IPv4 address(es) using `get_phone_url.py`.

1. Make sure your PC and phone can reach each other on the same local network (Wi-Fi, Ethernet router, Windows Mobile Hotspot, or USB tethering).
2. Look at the **Phone** bar at the top of the PC dashboard — it lists your live URL (`<PC-IP>:8090`).
3. Click **Copy** or type that URL into your phone's browser.
4. Click **Refresh IP** if you switched networks (e.g., moved from Wi-Fi to Hotspot).

### Find the Phone URL via Terminal
```powershell
python get_phone_url.py
```
For JSON output:
```powershell
python get_phone_url.py --json
```

### One-Time Windows Firewall Rule (If Phone Can't Connect)
Open **PowerShell as Administrator** and run:
```powershell
netsh advfirewall firewall add rule name="Image Studio 8090" dir=in action=allow protocol=TCP localport=8090
```

## 6. Command-Line Generation (Optional)

You can generate images directly without the web UI:
```powershell
python engine/generate_image.py --prompt "a quiet mountain lake at sunrise" --format 9:16 --steps 8 --output Output/lake.png
```

Available flags:
- `--prompt` (required): exact text prompt
- `--output`: output file path (default: `Output/image.png`)
- `--format`: `9:16`, `16:9`, or `1:1`
- `--width` / `--height`: custom dimensions (overrides `--format`)
- `--steps`: inference steps (default: `8`)
- `--cfg-scale`: guidance scale (default: `1.0`)
- `--seed`: fixed seed for repeatable results (default: `-1` random)

## 7. API Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/` | Serves the PC/Phone dashboard HTML |
| `GET` | `/api/network` | Returns `{port, urls: [{name, ip, url, primary}]}` |
| `GET` | `/api/images` | Returns `{files: [...]}` sorted newest first |
| `GET` | `/api/image?file=<name>` | Serves an image file from `Output/` |
| `POST` | `/api/generate` | Starts generation (`{prompt, format, steps, name}`) |
| `POST` | `/api/cancel` | Kills the active `sd-cli.exe` process tree |

## 8. Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| **Generate button is greyed out** | File name box is empty | Type a valid file name (letters, numbers, `-`, `_`) |
| **Phone cannot open URL** | Firewall blocking port `8090` or different network | Run the Admin `netsh` firewall rule above, and verify both devices are on the same network/hotspot |
| **Old IP shown after changing Wi-Fi** | Browser cached old bar | Click **Refresh IP** on the dashboard |
| **`sd-cli.exe not found`** | Missing binary | Copy `sd-cli.exe` and its DLLs into `engine\sd_cpp\` |
| **`model missing or incomplete`** | Missing or partial download | Verify all 3 files exist in `engine\models\z_image\` |
| **Generation fails or runs out of VRAM** | GPU memory full | Close other GPU apps, lower resolution to `9:16`/`1:1`, or keep `steps` at `8` |
| **Port `8090` already in use** | Server is already running | Stop old `python.exe` process or change `PORT` in `dashboard.py` and `DEFAULT_PORT` in `get_phone_url.py` |
