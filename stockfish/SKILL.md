---
name: stockfish
description: Use when the user wants a chess position analyzed with an engine (best move, evaluation, candidate lines, "what should I play here?"), asks whether a chess move is legal in a position (e.g. "is Nf3 legal here?", "can Black castle?"), gives a FEN string or a move sequence in SAN or UCI, or invokes /stockfish.
allowed-tools: Bash
---

# Stockfish Chess Analysis and Move Validation

Commands needing python-chess run under `~/.claude/skills/stockfish/.venv/bin/python`. Never hand-translate SAN to UCI: pass SAN to the tools (`--san`, `--san-moves`) and let python-chess convert it.

## Setup Check

```bash
python3 ~/.claude/skills/stockfish/scripts/find_stockfish.py
~/.claude/skills/stockfish/.venv/bin/python -c "import chess"
```

- Stockfish missing: `brew install stockfish` (macOS), `sudo apt install stockfish` (Linux), or `export STOCKFISH_PATH=/path/to/stockfish`.
- venv missing or `import chess` fails: run `install.sh` from the skill's source repo (creates `~/.claude/skills/stockfish/.venv` with python-chess).

## Legality Check

```bash
~/.claude/skills/stockfish/.venv/bin/python ~/.claude/skills/stockfish/scripts/validate_move.py \
  --fen "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1" \
  --san "Nf3"          # or: --uci "g1f3"; add --format json for machine output
```

| Exit | Meaning |
|---|---|
| `0` | Legal; prints SAN and UCI forms plus capture/check/promotion details |
| `1` | Illegal in this position (or ambiguous SAN) |
| `2` | Bad input: invalid FEN, malformed move, or python-chess missing |

Legality depends on the full FEN: side to move, castling rights, en passant square. `O-O` means castling for whichever side is to move.

## Analysis

```bash
~/.claude/skills/stockfish/.venv/bin/python ~/.claude/skills/stockfish/scripts/analyze.py \
  --san-moves "e4 e5 Nf3 Nc6 Bb5" --mode multipv --lines 3 --depth 18
```

Use `--fen "<FEN>"` for a given position. Moves (`--san-moves` or `--moves`) are applied from `--fen` if given, else from the start position. With UCI-only input (`--fen`, `--moves`), plain `python3` also works.

| Option | Default | Description |
|---|---|---|
| `--mode` | `multipv` | `best-move`, `multipv`, or `evaluate` |
| `--fen` | start position | Position to analyze (all 6 FEN fields) |
| `--san-moves` | — | SAN moves, e.g. `"e4 e5 Nf3"` or `"1. e4 e5 2. Nf3"` (needs venv python) |
| `--moves` | — | UCI moves, e.g. `"e2e4 e7e5 g1f3"` (exclusive with `--san-moves`) |
| `--depth` | `18` | 12 = quick (~0.3s), 18 = normal (~1-3s), 24+ = deep (5-15s+) |
| `--movetime` | `0` | Search time in ms; overrides `--depth` when > 0 |
| `--lines` | `3` | Number of candidate lines in multipv mode |

## Interpreting Output

- Scores are normalized to White's view: `+0.5` slight White edge, `+2.0` significant, `+5.0` decisive; negative favors Black.
- `Mate in N (White wins)` / `Mated in N (Black wins)`: forced mate seen.
- Engine moves are UCI (`g1f3`, `e1g1` = White O-O, `e8g8` = Black O-O, `e7e8q` = promotion). When reporting to the user, give SAN; confirm a conversion with `validate_move.py --uci <move>` if unsure.

## Reference Files

- `references/fen-notation.md`: FEN fields, common positions, SAN vs UCI, validation outcomes
- `references/uci-protocol.md`: raw UCI commands and responses, for debugging the engine

## Authorship

- Human author: Mark Castelluccio
- AI assistance: Claude (Claude Code)
- AI assistance (move validator): GPT-5.3-Codex (GitHub Copilot)
