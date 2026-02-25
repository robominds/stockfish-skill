#!/usr/bin/env python3
"""
Stockfish Chess Analysis Script
Wraps the UCI protocol for position analysis.

Usage:
  analyze.py --mode best-move [--fen FEN | --moves MOVES] [--depth N] [--movetime MS]
  analyze.py --mode multipv   [--fen FEN | --moves MOVES] [--lines N] [--depth N]
  analyze.py --mode evaluate  [--fen FEN | --moves MOVES] [--depth N]

Exit codes:
  0  Success, analysis printed to stdout
  1  Error (binary not found, invalid position, timeout)
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from typing import Optional

# ---------------------------------------------------------------------------
# Binary discovery
# ---------------------------------------------------------------------------

SEARCH_PATHS = [
    os.environ.get("STOCKFISH_PATH", ""),
    "/opt/homebrew/bin/stockfish",
    "/usr/local/bin/stockfish",
    "/usr/bin/stockfish",
]


def find_stockfish() -> str:
    for path in SEARCH_PATHS:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    found = shutil.which("stockfish")
    if found:
        return found
    raise RuntimeError(
        "Stockfish not found.\n"
        "Install with: brew install stockfish\n"
        "Or set the STOCKFISH_PATH environment variable."
    )


# ---------------------------------------------------------------------------
# Engine wrapper
# ---------------------------------------------------------------------------

class StockfishEngine:
    def __init__(self, binary: str):
        self.proc = subprocess.Popen(
            [binary],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self.engine_name = "Stockfish"

    def _send(self, cmd: str) -> None:
        self.proc.stdin.write(cmd + "\n")
        self.proc.stdin.flush()

    def _read_until(self, prefix: str, timeout: float = 30.0) -> list[str]:
        lines: list[str] = []
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            line = self.proc.stdout.readline()
            if not line:
                break
            line = line.strip()
            if line:
                lines.append(line)
            if line.startswith(prefix):
                break
        return lines

    def initialize(self) -> None:
        self._send("uci")
        for line in self._read_until("uciok", timeout=10):
            if line.startswith("id name"):
                self.engine_name = line.removeprefix("id name").strip()
        self._send("isready")
        self._read_until("readyok", timeout=10)

    def set_multipv(self, n: int) -> None:
        self._send(f"setoption name MultiPV value {n}")

    def set_position(self, fen: Optional[str], moves: Optional[str]) -> None:
        if fen:
            cmd = f"position fen {fen}"
        else:
            moves = (moves or "").strip()
            cmd = "position startpos" + (f" moves {moves}" if moves else "")
        self._send(cmd)

    def go(self, depth: int, movetime: int) -> list[str]:
        if movetime > 0:
            self._send(f"go movetime {movetime}")
        else:
            self._send(f"go depth {depth}")
        return self._read_until("bestmove", timeout=120.0)

    def quit(self) -> None:
        try:
            self._send("quit")
            self.proc.wait(timeout=5)
        except Exception:
            self.proc.kill()


# ---------------------------------------------------------------------------
# UCI output parsing
# ---------------------------------------------------------------------------

def _parse_int(tokens: list[str], key: str) -> Optional[int]:
    try:
        idx = tokens.index(key)
        return int(tokens[idx + 1])
    except (ValueError, IndexError):
        return None


def parse_info_lines(lines: list[str]) -> list[dict]:
    """
    Parse UCI 'info depth ... multipv ... score ... pv ...' lines.
    Returns a list of dicts, one per multipv line at the final depth seen.
    """
    # Collect the last info line per (multipv) slot
    by_pv: dict[int, dict] = {}
    for line in lines:
        if not line.startswith("info "):
            continue
        tokens = line.split()

        depth = _parse_int(tokens, "depth")
        if depth is None:
            continue

        pv_index = _parse_int(tokens, "multipv") or 1

        # Score
        score_cp: Optional[int] = None
        score_mate: Optional[int] = None
        if "score" in tokens:
            si = tokens.index("score")
            if si + 2 < len(tokens):
                kind = tokens[si + 1]
                val = int(tokens[si + 2])
                if kind == "cp":
                    score_cp = val
                elif kind == "mate":
                    score_mate = val

        # Principal variation
        pv: list[str] = []
        if "pv" in tokens:
            pi = tokens.index("pv")
            pv = tokens[pi + 1:]

        by_pv[pv_index] = {
            "pv_index": pv_index,
            "depth": depth,
            "score_cp": score_cp,
            "score_mate": score_mate,
            "pv": pv,
        }

    return [by_pv[k] for k in sorted(by_pv)]


def parse_bestmove(lines: list[str]) -> Optional[str]:
    for line in lines:
        if line.startswith("bestmove"):
            parts = line.split()
            if len(parts) >= 2 and parts[1] != "(none)":
                return parts[1]
    return None


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------

def format_score(cp: Optional[int], mate: Optional[int], side_to_move: str = "w") -> str:
    """
    side_to_move: 'w' or 'b' — Stockfish scores are from the perspective of
    the side to move; we normalise to White's perspective for display.
    """
    flip = -1 if side_to_move == "b" else 1
    if mate is not None:
        m = mate * flip
        if m > 0:
            return f"Mate in {m} (White wins)"
        elif m < 0:
            return f"Mated in {abs(m)} (Black wins)"
        else:
            return "Mate in 0"
    if cp is not None:
        pawns = (cp * flip) / 100.0
        if abs(pawns) < 0.05:
            return "Equal (0.00)"
        side = "White" if pawns > 0 else "Black"
        return f"{pawns:+.2f} ({side} advantage)"
    return "Unknown"


def uci_to_san_hint(move: str) -> str:
    """Very lightweight UCI → display helper (does not convert to full SAN)."""
    if len(move) < 4:
        return move
    promo = f"={move[4].upper()}" if len(move) == 5 else ""
    return f"{move[:2]}-{move[2:4]}{promo}"


def pv_to_display(pv: list[str]) -> str:
    return " ".join(pv[:8]) + ("..." if len(pv) > 8 else "")


def side_from_fen(fen: Optional[str], moves: Optional[str]) -> str:
    """Determine which side is to move."""
    if fen:
        parts = fen.split()
        if len(parts) >= 2:
            return parts[1]
    # Count moves from startpos
    if moves:
        count = len(moves.strip().split())
        return "b" if count % 2 == 1 else "w"
    return "w"


# ---------------------------------------------------------------------------
# Main analysis function
# ---------------------------------------------------------------------------

def run_analysis(
    fen: Optional[str],
    moves: Optional[str],
    mode: str,
    depth: int,
    movetime: int,
    lines: int,
) -> None:
    binary = find_stockfish()
    engine = StockfishEngine(binary)
    engine.initialize()

    multipv = lines if mode == "multipv" else 1
    if multipv > 1:
        engine.set_multipv(multipv)

    engine.set_position(fen, moves)

    start = time.monotonic()
    raw_lines = engine.go(depth, movetime)
    elapsed = time.monotonic() - start

    engine.quit()

    # Determine side to move for score normalisation
    side = side_from_fen(fen, moves)

    # Display position header
    if fen:
        pos_display = fen
    else:
        pos_display = "startpos" + (f" moves {moves}" if moves and moves.strip() else "")
    print(f"Position: {pos_display}")

    # Parse
    info_entries = parse_info_lines(raw_lines)
    best_move = parse_bestmove(raw_lines)
    depth_reached = info_entries[-1]["depth"] if info_entries else depth

    print(f"Analysis depth: {depth_reached}")
    print()

    if not best_move:
        print("No legal moves available (checkmate or stalemate).")
        return

    # Best move line
    if info_entries:
        top = info_entries[0]
        score_str = format_score(top["score_cp"], top["score_mate"], side)
    else:
        score_str = "N/A"

    print(f"Best move: {best_move}  ({score_str})")
    print()

    if mode == "multipv" and len(info_entries) > 1:
        print(f"Top {len(info_entries)} lines:")
        for entry in info_entries:
            sc = format_score(entry["score_cp"], entry["score_mate"], side)
            pv_str = pv_to_display(entry["pv"])
            print(f"  {entry['pv_index']}. {entry['pv'][0] if entry['pv'] else best_move:<8}  {sc:<35}  {pv_str}")
        print()

    print(f"Engine: {engine.engine_name}  ({elapsed:.1f}s)")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze a chess position with Stockfish."
    )
    parser.add_argument(
        "--mode",
        choices=["best-move", "multipv", "evaluate"],
        default="multipv",
        help="Analysis mode (default: multipv)",
    )
    parser.add_argument("--fen", help="FEN string for the position")
    parser.add_argument(
        "--moves",
        help="Space-separated UCI moves from startpos (e.g. 'e2e4 e7e5 g1f3')",
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=18,
        help="Search depth (default: 18)",
    )
    parser.add_argument(
        "--movetime",
        type=int,
        default=0,
        help="Analysis time in milliseconds (overrides --depth if > 0)",
    )
    parser.add_argument(
        "--lines",
        type=int,
        default=3,
        help="Number of top moves to show in multipv mode (default: 3)",
    )
    args = parser.parse_args()

    if not args.fen and not (args.moves is not None):
        # Default to startpos
        args.moves = ""

    try:
        run_analysis(
            fen=args.fen,
            moves=args.moves,
            mode=args.mode,
            depth=args.depth,
            movetime=args.movetime,
            lines=args.lines,
        )
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
