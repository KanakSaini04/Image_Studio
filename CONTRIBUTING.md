# Contributing to Image Studio

Thanks for helping improve **Image Studio**.

## Guidelines

1. **Keep Core Dependencies Zero:** `dashboard.py`, `get_phone_url.py`, and `engine/generate_image.py` should use only the Python standard library whenever possible.
2. **Preserve Raw Prompting:** Never add hidden prefixes, suffixes, or prompt-rewriting rules to the default generation path.
3. **Never Commit Large Files:** Do not commit model weights (`engine/models/`), binaries (`engine/sd_cpp/`), generated images (`Output/`), or local IDE folders (`.idea/`).
4. **Verify Before Committing:**
   ```powershell
   python -m py_compile dashboard.py get_phone_url.py engine/generate_image.py
   ```
5. **Keep Docs in Sync:** Update `docs/API.md`, `docs/SRS.md`, or `docs/MANUAL.md` when changing endpoints, flags, or UI behavior.
6. **Commit Messages:** Use short, clear imperative messages (e.g., `Add seed input to dashboard`).
