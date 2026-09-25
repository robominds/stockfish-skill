#!/usr/bin/env python3
"""
Validate whether a chess move (UCI or SAN) is legal in a given FEN position.

Authorship:
    Human author: Mark Castelluccio
    AI assistance: GPT-5.3-Codex (GitHub Copilot); Claude (Claude Code)

Requires python-chess; run with the skill venv:
  ~/.claude/skills/stockfish/.venv/bin/python validate_move.py --fen "<FEN>" --uci e2e4
  ~/.claude/skills/stockfish/.venv/bin/python validate_move.py --fen "<FEN>" --san Nf3

Exit codes:
  0  Move is legal in the given position
  1  Move is not legal (or SAN is ambiguous) in the given position
  2  Invalid input (bad FEN / malformed move) or environment error
"""

from __future__ import annotations

import argparse
import json
import sys


def _import_chess():
    try:
        import chess  # type: ignore
    except ImportError:
        print(
            "ERROR: python-chess is not installed for this interpreter. Use "
            "~/.claude/skills/stockfish/.venv/bin/python (create it with the "
            "skill's install.sh).",
            file=sys.stderr,
        )
        sys.exit(2)
    return chess


def validate_move(fen: str, uci_move: str | None = None, san_move: str | None = None) -> tuple[int, dict]:
    chess = _import_chess()
    base = {"fen": fen, "uci": uci_move, "san": san_move}

    try:
        board = chess.Board(fen)
    except ValueError as exc:
        return 2, {**base, "ok": False, "error": "invalid_fen", "message": str(exc)}

    if san_move is not None:
        try:
            move = board.parse_san(san_move)
        except chess.AmbiguousMoveError as exc:
            return 1, {**base, "ok": False, "error": "ambiguous_san", "message": str(exc),
                       "side_to_move": "white" if board.turn else "black"}
        except chess.IllegalMoveError as exc:
            return 1, {**base, "ok": False, "error": "illegal_move", "message": str(exc),
                       "side_to_move": "white" if board.turn else "black"}
        except ValueError as exc:  # InvalidMoveError: malformed SAN
            return 2, {**base, "ok": False, "error": "invalid_san", "message": str(exc)}
        uci_move = move.uci()
    else:
        try:
            move = chess.Move.from_uci(uci_move)
        except ValueError as exc:
            return 2, {**base, "ok": False, "error": "invalid_uci", "message": str(exc)}

    is_legal = move in board.legal_moves
    piece = board.piece_at(move.from_square)

    payload = {
        "ok": is_legal,
        "fen": fen,
        "uci": uci_move,
        "san": board.san(move) if is_legal else san_move,
        "side_to_move": "white" if board.turn else "black",
        "piece": piece.symbol() if piece else None,
        "from": chess.square_name(move.from_square),
        "to": chess.square_name(move.to_square),
        "is_capture": board.is_capture(move),
        "is_check": board.gives_check(move) if is_legal else False,
        "is_promotion": move.promotion is not None,
    }

    if is_legal:
        return 0, payload

    payload["error"] = "illegal_move"
    payload["message"] = "Move is syntactically valid UCI but illegal in this position."
    return 1, payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate whether a UCI or SAN move is legal in a given FEN position."
    )
    parser.add_argument("--fen", required=True, help="FEN string for the position")
    move = parser.add_mutually_exclusive_group(required=True)
    move.add_argument("--uci", help="UCI move, e.g. e2e4, e1g1, e7e8q")
    move.add_argument("--san", help="SAN move, e.g. Nf3, exd5, O-O, e8=Q")
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    code, payload = validate_move(args.fen, uci_move=args.uci, san_move=args.san)

    if args.format == "json":
        print(json.dumps(payload, separators=(",", ":")))
        return code

    if payload.get("ok"):
        print(
            f"LEGAL: {payload['san']} ({payload['uci']}) is legal for "
            f"{payload['side_to_move']} to move."
        )
        print(
            f"DETAILS: piece={payload['piece']} from={payload['from']} to={payload['to']} "
            f"capture={payload['is_capture']} check={payload['is_check']} promotion={payload['is_promotion']}"
        )
        return code

    error = payload.get("error", "unknown_error")
    message = payload.get("message", "Validation failed.")
    print(f"INVALID ({error}): {message}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
