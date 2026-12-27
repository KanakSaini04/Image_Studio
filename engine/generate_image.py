#!/usr/bin/env python3
"""
Image_Studio — Standalone 100% offline image generator.
Uses stable-diffusion.cpp (sd-cli.exe) with Z-Image-Turbo GGUF.
Exact raw prompt only — zero prompt modification.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ENGINE_DIR.parent
SD_CPP_DIR = ENGINE_DIR / "sd_cpp"
Z_MODELS_DIR = ENGINE_DIR / "models" / "z_image"
DEFAULT_OUT_DIR = PROJECT_ROOT / "Output"

DEFAULT_DIFFUSION = Z_MODELS_DIR / "z_image_turbo-Q3_K.gguf"
DEFAULT_LLM = Z_MODELS_DIR / "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"
DEFAULT_VAE = Z_MODELS_DIR / "ae.safetensors"


def find_sd_cli() -> Path:
    for c in (SD_CPP_DIR / "sd-cli.exe", SD_CPP_DIR / "bin" / "Release" / "sd-cli.exe"):
        if c.exists():
            return c
    found = list(SD_CPP_DIR.rglob("sd-cli.exe"))
    if found:
        return found[0]
    raise FileNotFoundError(f"sd-cli.exe not found under {SD_CPP_DIR}")


def generate_image(
    prompt: str,
    output_path: Path,
    width: int = 576,
    height: int = 1024,
    steps: int = 8,
    cfg_scale: float = 1.0,
    seed: int = -1,
) -> Path:
    sd_cli = find_sd_cli()
    for label, p in [("Diffusion", DEFAULT_DIFFUSION), ("LLM", DEFAULT_LLM), ("VAE", DEFAULT_VAE)]:
        if not p.exists() or p.stat().st_size < 1_000_000:
            raise FileNotFoundError(f"{label} model missing or incomplete: {p}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(sd_cli),
        "--diffusion-model", str(DEFAULT_DIFFUSION),
        "--vae", str(DEFAULT_VAE),
        "--llm", str(DEFAULT_LLM),
        "-p", prompt.strip(),
        "--cfg-scale", str(cfg_scale),
        "--steps", str(steps),
        "-W", str(width),
        "-H", str(height),
        "-s", str(seed),
        "-o", str(output_path),
        "--offload-to-cpu",
        "--diffusion-fa",
        "--clip-on-cpu",
        "--vae-tiling",
        "--vae-conv-direct",
        "-v",
    ]

    env = os.environ.copy()
    torch_lib = Path(sys.prefix) / "Lib" / "site-packages" / "torch" / "lib"
    extra_paths = [str(sd_cli.parent)]
    if torch_lib.exists():
        extra_paths.append(str(torch_lib))
    env["PATH"] = os.pathsep.join(extra_paths + [env.get("PATH", "")])

    t0 = time.perf_counter()
    res = subprocess.run(cmd, env=env, cwd=str(sd_cli.parent))
    if res.returncode != 0:
        raise RuntimeError(f"sd-cli.exe exited with code {res.returncode}")

    elapsed = time.perf_counter() - t0
    size_mb = output_path.stat().st_size / (1024.0 * 1024.0) if output_path.exists() else 0.0
    print(f"[DONE] {output_path} ({size_mb:.2f} MB) in {elapsed:.1f}s")
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Standalone offline image generator.")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT_DIR / "image.png")
    parser.add_argument("--format", choices=["9:16", "16:9", "1:1"], default="9:16")
    parser.add_argument("--width", type=int, default=None)
    parser.add_argument("--height", type=int, default=None)
    parser.add_argument("--steps", type=int, default=8)
    parser.add_argument("--cfg-scale", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=-1)
    args = parser.parse_args()

    if args.width and args.height:
        w, h = args.width, args.height
    elif args.format == "9:16":
        w, h = 576, 1024
    elif args.format == "16:9":
        w, h = 1024, 576
    else:
        w, h = 768, 768

    generate_image(
        prompt=args.prompt,
        output_path=args.output,
        width=w,
        height=h,
        steps=args.steps,
        cfg_scale=args.cfg_scale,
        seed=args.seed,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
