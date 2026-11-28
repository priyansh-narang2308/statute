"""Robust, verified downloader for large AutoScientist adapter archives.
Features:
- timeout=None to prevent premature socket close on large multi-GB models.
- Atomic download to .tmp file.
- Header Content-Length validation against downloaded bytes.
- Integrity verification via tar listing.
"""
from __future__ import annotations

import sys
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption

def download_adapter(run_id: str, output_name: str):
    target_dir = ROOT / "models" / "adapters"
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / output_name
    temp_path = target_dir / f"{output_name}.tmp"

    print(f"==================================================")
    print(f"Downloading Run: {run_id}")
    print(f"Target: {output_name}")
    print(f"==================================================")

    client = adaption.Adaption(timeout=None)

    with client.autoscientist.with_streaming_response.download(run_id, timeout=None) as response:
        headers = dict(response.headers)
        expected_size = int(headers.get("content-length", 0))
        print(f"Expected Size: {expected_size:,} bytes ({expected_size / 1e6:.2f} MB)")

        bytes_written = 0
        with open(temp_path, "wb") as f:
            for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
                    bytes_written += len(chunk)
                    if expected_size > 0:
                        pct = (bytes_written / expected_size) * 100
                        print(f"\rProgress: {bytes_written / 1e6:.1f} MB / {expected_size / 1e6:.1f} MB ({pct:.1f}%)", end="", flush=True)
                    else:
                        print(f"\rProgress: {bytes_written / 1e6:.1f} MB", end="", flush=True)

        print("\nDownload stream finished. Validating bytes...")
        if expected_size > 0 and bytes_written != expected_size:
            raise IOError(f"Byte mismatch! Expected {expected_size} bytes, got {bytes_written} bytes.")

    if target_path.exists():
        target_path.unlink()
    temp_path.rename(target_path)
    print(f"Renamed to {target_path.name}.")

    print("Verifying archive integrity with tar...")
    check = subprocess.run(["tar", "-tf", str(target_path)], capture_output=True, text=True)
    if check.returncode != 0:
        raise ValueError(f"Corrupt tar archive! tar error: {check.stderr}")

    print("Archive integrity verified. Files inside:")
    for line in check.stdout.splitlines()[:10]:
        print(f"  {line}")
    print(f"SUCCESS: {target_path.name} is ready for publishing.\n")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 download_adapter.py <run_id> <output_name>")
        sys.exit(1)
    download_adapter(sys.argv[1], sys.argv[2])
