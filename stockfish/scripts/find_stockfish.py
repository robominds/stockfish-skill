#!/usr/bin/env python3
"""
Locate the local Stockfish binary and print diagnostic info.

Usage: python3 find_stockfish.py
Prints the Stockfish binary path and version on success.
Exit 0 on success, 1 if not found.
"""

import os
import shutil
import subprocess
import sys

SEARCH_PATHS = [
    os.environ.get("STOCKFISH_PATH", ""),
    "/opt/homebrew/bin/stockfish",
    "/usr/local/bin/stockfish",
    "/usr/bin/stockfish",
]


def find_stockfish() -> str | None:
    for path in SEARCH_PATHS:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return shutil.which("stockfish")


def get_version(binary: str) -> str:
    try:
        proc = subprocess.Popen(
            [binary],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        proc.stdin.write("uci\n")
        proc.stdin.flush()
        for _ in range(50):
            line = proc.stdout.readline().strip()
            if line.startswith("id name"):
                proc.stdin.write("quit\n")
                proc.stdin.flush()
                proc.wait(timeout=5)
                return line.removeprefix("id name").strip()
        proc.stdin.write("quit\n")
        proc.stdin.flush()
        proc.wait(timeout=5)
        return "unknown"
    except Exception as e:
        return f"error: {e}"


def main():
    binary = find_stockfish()
    if not binary:
        print("Stockfish not found.", file=sys.stderr)
        print("Install with: brew install stockfish", file=sys.stderr)
        print("Or set the STOCKFISH_PATH environment variable.", file=sys.stderr)
        sys.exit(1)

    version = get_version(binary)
    print(f"Found: {binary}")
    print(f"Engine: {version}")


if __name__ == "__main__":
    main()
