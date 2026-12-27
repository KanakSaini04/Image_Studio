# Changelog

All notable changes to **Image Studio** are documented here.

## [1.0.0] - 2026-12-27

### Added
- Standalone offline image generator (`engine/generate_image.py`) using `stable-diffusion.cpp` (`sd-cli.exe`) and Z-Image-Turbo GGUF models with exact raw prompts.
- Local PC + phone web dashboard (`dashboard.py`, port `8090`) with responsive dark UI, required filename validation, live elapsed timer, **Generate ↔ Cancel** toggle, and Saved Images gallery.
- Automatic LAN IPv4 detection script (`get_phone_url.py`) and `/api/network` endpoint with **Copy** and **Refresh IP** controls on the dashboard.
- Silent Windows launcher (`Start_Image_Studio.vbs`) and custom app icon (`dashboard.ico`).
- Project documentation: `README.md`, `requirements.txt`, `LICENSE` (MIT), `docs/MANUAL.md`, `docs/SRS.md`, `docs/ARCHITECTURE.md`, `docs/API.md`, `CONTRIBUTING.md`, and `.gitignore`.

### Removed
- Unused `sd-server.exe`, `start-server.bat`, `start-server.sh`, Python cache folders, and unused `socket` import in `dashboard.py`.
