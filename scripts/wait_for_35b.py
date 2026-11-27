"""Wait for the 35B MoE AutoScientist run to complete and print its final report.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

import adaption

def main():
    client = adaption.Adaption()
    run_id = "aa60178b-5e46-470b-b1a9-56047419b0d3"
    print(f"Tracking 35B AutoScientist Run: {run_id}")
    
    poll_count = 0
    while True:
        try:
            run = client.autoscientist.get(run_id)
            status = getattr(run, "status", "unknown")
            iters = getattr(run, "iterations_completed", 0)
            max_iters = getattr(run, "max_iterations", 3)
            win_rate = getattr(run, "best_win_rate", None)
            
            poll_count += 1
            if poll_count % 2 == 1:  # Print every 60s
                print(f"[{time.strftime('%H:%M:%S')}] Status: {status} | Iterations: {iters}/{max_iters} | Best Win Rate: {win_rate}")
                
            if status in ("succeeded", "failed", "cancelled"):
                print("\n" + "=" * 50)
                print(f"35B AutoScientist RUN FINISHED: {status.upper()}")
                print(f"Completed At: {getattr(run, 'completed_at', None)}")
                print(f"Iterations: {iters}/{max_iters}")
                print(f"Best Win Rate: {win_rate}")
                print(f"Download Available: {getattr(run, 'download_available', False)}")
                print(f"Error: {getattr(run, 'error', None)}")
                if getattr(run, "best_hyperparams", None):
                    print(f"Best Hyperparams: {run.best_hyperparams}")
                print("=" * 50)
                if status == "succeeded":
                    return 0
                else:
                    return 1
        except Exception as e:
            print(f"Transient error polling: {e}")
            
        time.sleep(30)

if __name__ == "__main__":
    sys.exit(main())
