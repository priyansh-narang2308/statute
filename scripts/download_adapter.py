"""Robust, verified downloader for large AutoScientist adapter archives.
Features:
- Uses curl with TCP keepalive and automatic stall/drop detection & retry loop.
- Atomic download to .tmp file.
- Header Content-Length validation against downloaded bytes.
- Integrity verification via tar listing.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption


def get_expected_size(run_id: str) -> int:
    client = adaption.Adaption(timeout=30.0)
    with client.autoscientist.with_streaming_response.download(run_id) as response:
        return int(dict(response.headers).get("content-length", 0))


def download_adapter(run_id: str, output_name: str, max_attempts: int = 3) -> None:
    target_dir = ROOT / "models" / "adapters"
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / output_name
    temp_path = target_dir / f"{output_name}.tmp"

    api_key = os.environ.get("ADAPTION_API_KEY")
    if not api_key:
        raise ValueError("ADAPTION_API_KEY missing in environment.")

    client = adaption.Adaption(timeout=30.0)
    url = f"{str(client.base_url).rstrip('/')}/api/v1/autoscientist/{run_id}/download"
    expected_size = get_expected_size(run_id)

    print("==================================================")
    print(f"Downloading Run: {run_id}")
    print(f"Target: {output_name}")
    print(f"Expected Size: {expected_size:,} bytes ({expected_size / 1e6:.2f} MB)")
    print("==================================================")

    for attempt in range(1, max_attempts + 1):
        if temp_path.exists():
            temp_path.unlink()
        print(f"Attempt {attempt}/{max_attempts} via curl (TCP keepalive enabled)...")
        cmd = [
            "curl",
            "-fSL",
            "--keepalive-time", "30",
            "--speed-time", "60",
            "--speed-limit", "1024",
            "-H", f"Authorization: Bearer {api_key}",
            "-o", str(temp_path),
            url,
        ]
        res = subprocess.run(cmd)
        actual_size = temp_path.stat().st_size if temp_path.exists() else 0
        if res.returncode == 0 and (expected_size == 0 or actual_size == expected_size):
            print(f"Download complete: {actual_size:,} bytes verified.")
            break
        print(
            f"Attempt {attempt} incomplete (rc={res.returncode}, bytes={actual_size:,}/{expected_size:,}).",
            file=sys.stderr,
        )
        if attempt == max_attempts:
            raise IOError(
                f"Failed after {max_attempts} attempts: got {actual_size:,} bytes, expected {expected_size:,} bytes."
            )
        time.sleep(5 * attempt)

    if target_path.exists():
        target_path.unlink()
    temp_path.rename(target_path)
    print(f"Renamed to {target_path.name}.")

    print("Verifying archive integrity with tar...")
    check = subprocess.run(["tar", "-tf", str(target_path)], capture_output=True, text=True)
    if check.returncode != 0:
        raise ValueError(f"Corrupt tar archive! tar error: {check.stderr}")

    print("Archive integrity verified. Sample files:")
    for line in check.stdout.splitlines()[:10]:
        print(f"  {line}")
    print(f"SUCCESS: {target_path.name} is ready for publishing.\n")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 download_adapter.py <run_id> <output_name>")
        sys.exit(1)
    download_adapter(sys.argv[1], sys.argv[2])
