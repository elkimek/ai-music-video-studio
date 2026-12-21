#!/usr/bin/env python3
"""
Portable gentle CUDA keep-alive daemon for cloud GPU sessions (e.g. Google Colab G4).
Prevents idle session reclamation while reviewing rendered clips between batches.

Usage:
  python3 colab_g4_keepalive.py --colab-bin /path/to/colab --session my-gpu-session --interval 150

Stop immediately (Ctrl+C / kill) and run `colab stop --all` once all clips are approved!
"""
import argparse
import subprocess
import tempfile
import time
from pathlib import Path

REMOTE_PING = """import torch, time
x = torch.randn(2048, 2048, device="cuda")
y = x @ x
torch.cuda.synchronize()
del x, y
print("GPU keepalive ok", time.strftime("%H:%M:%S"))
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--colab-bin", default="colab", help="Path to colab CLI binary")
    ap.add_argument("--session", required=True, help="Active Colab session name")
    ap.add_argument("--interval", type=int, default=150, help="Seconds between CUDA pings")
    args = ap.parse_args()

    ping_file = Path(tempfile.gettempdir()) / f"gpu_keepalive_{args.session}.py"
    ping_file.write_text(REMOTE_PING)
    print(f"Starting gentle CUDA keep-alive on session '{args.session}' every {args.interval}s...", flush=True)

    while True:
        try:
            r = subprocess.run(
                [args.colab_bin, "exec", "-s", args.session, "-f", str(ping_file)],
                timeout=60,
                check=False,
            )
            if r.returncode != 0:
                print(f"[warn] keepalive rc={r.returncode}", flush=True)
        except Exception as e:
            print(f"[warn] keepalive error: {e}", flush=True)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
