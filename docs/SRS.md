# Software Requirements Specification (SRS)

**Project:** Image Studio  
**Version:** 1.0.0  
**Author:** Kanak Saini  
**Date:** 2026-12-27  

## 1. Purpose
Image Studio is a standalone, 100% offline local web application for generating images on Windows using Z-Image-Turbo (GGUF) and `stable-diffusion.cpp` (`sd-cli.exe`), controllable from both a PC browser and a phone on the same local network.

## 2. Scope
- Runs locally on Windows 10/11 with no cloud APIs or internet access required during generation.
- Provides a browser-based dashboard on port `8090` and an optional command-line generator.
- Automatically detects active local IPv4 address(es) for phone access.
- Excludes model weights, binaries, and generated images from version control.

## 3. Functional Requirements

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| **FR-1** | **Exact Raw Prompting:** Pass the user prompt verbatim to `sd-cli.exe` with no hidden prefixes, suffixes, or prompt rewriting. | High | Implemented |
| **FR-2** | **Aspect Ratio & Steps Selection:** Support `9:16` (`576×1024`), `16:9` (`1024×576`), `1:1` (`768×768`), and `steps` range `4`–`20` (default `8`). | High | Implemented |
| **FR-3** | **Required Safe File Naming:** Disable generation until a filename is provided; sanitize characters to alphanumeric, `-`, and `_`; reject empty or invalid names with HTTP `400`. | High | Implemented |
| **FR-4** | **Real-Time Timer & Cancel:** Display live elapsed seconds while generating. Toggle the primary button from **Generate** to **Cancel**; canceling terminates the running `sd-cli.exe` process tree via `taskkill /F /T /PID` and restores **Generate**. | High | Implemented |
| **FR-5** | **Auto Phone IP Detection:** Detect active IPv4 address(es) across Wi-Fi, Ethernet, Hotspot, or USB tethering via `get_phone_url.py` and expose them in `/api/network` and the PC dashboard bar with **Copy** and **Refresh IP** actions. | High | Implemented |
| **FR-6** | **Saved Images Gallery:** List generated images from `Output/` sorted newest first and serve them safely (blocking path traversal outside `Output/`). | Medium | Implemented |
| **FR-7** | **Silent Windows Launch:** Provide `Start_Image_Studio.vbs` to start the server hidden without keeping a console window open. | Medium | Implemented |
| **FR-8** | **CLI Generation:** Allow direct command-line invocation via `engine/generate_image.py` supporting `--prompt`, `--output`, `--format`, `--width`, `--height`, `--steps`, `--cfg-scale`, and `--seed`. | Medium | Implemented |

## 4. Non-Functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| **NFR-1** | **Offline Privacy** | Zero external network calls or telemetry during image generation. |
| **NFR-2** | **Minimal Dependencies** | Core server, IP detector, and engine wrapper use only the Python standard library (Python 3.10+). |
| **NFR-3** | **Hardware Efficiency** | Must run within 4 GB VRAM (tested on NVIDIA RTX 2050) using `--offload-to-cpu --clip-on-cpu --vae-tiling --vae-conv-direct`. |
| **NFR-4** | **Performance** | Typical generation time is ~45s for `576×1024` at `8` steps on RTX 2050. |
| **NFR-5** | **Path Safety** | `/api/image` resolves requested filenames strictly within `Output/` and rejects directory traversal. |
| **NFR-6** | **Responsiveness** | Web UI adapts cleanly to desktop and mobile viewports. |

## 5. External Interfaces
- **User Interface:** Single-page dark HTML/CSS/JS dashboard served at `GET /`.
- **Network API:** JSON HTTP endpoints over port `8090` (see [API.md](API.md)).
- **Subprocess Interface:** Invokes `engine/sd_cpp/sd-cli.exe` via Python `subprocess.Popen` / `subprocess.run`.
- **Filesystem Interface:** Reads models from `engine/models/z_image/` and writes PNG outputs to `Output/`.

## 6. Constraints & Assumptions
- Target OS is Windows 10/11 (64-bit); `taskkill` and `ipconfig` are Windows-specific.
- Phone access requires both devices to be on the same reachable local network and port `8090` allowed through Windows Firewall.
- Model files (`z_image_turbo-Q3_K.gguf`, `Qwen3-4B-Instruct-2507-Q4_K_M.gguf`, `ae.safetensors`) and `sd-cli.exe` DLLs must be installed locally.

## 7. Out of Scope
- Cloud hosting, user authentication, or public internet exposure.
- Multi-user job queueing (single active generation process at a time).
- Built-in prompt enhancer, style presets, or inpainting/upscaling UI.
