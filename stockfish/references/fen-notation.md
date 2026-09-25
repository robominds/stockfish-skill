# FEN Notation Reference

Forsyth-Edwards Notation (FEN) is the standard way to describe a chess position as a single string. Stockfish and all UCI engines accept FEN strings to set up positions.

---

## FEN Format

A FEN string has six fields separated by spaces:

```
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
│                                               │ │    │  │ │
│                                               │ │    │  │ └── Fullmove number
│                                               │ │    │  └──── Halfmove clock
│                                               │ │    └─────── En passant target square
│                                               │ └──────────── Castling availability
│                                               └────────────── Active color
└────────────────────────────────────────────────────────────── Piece placement
```

### Field 1: Piece Placement

Ranks are listed from rank 8 (Black's back rank) to rank 1 (White's back rank), separated by `/`.

Within each rank, pieces left to right (a-file to h-file):

| Symbol | Piece |
|---|---|
| `K` | White King |
| `Q` | White Queen |
| `R` | White Rook |
| `B` | White Bishop |
| `N` | White Knight |
| `P` | White Pawn |
| `k` | Black King |
| `q` | Black Queen |
| `r` | Black Rook |
| `b` | Black Bishop |
| `n` | Black Knight |
| `p` | Black Pawn |

Numbers represent consecutive empty squares. `4P3` = 4 empty, White pawn, 3 empty.

### Field 2: Active Color

`w` = White to move, `b` = Black to move.

### Field 3: Castling Availability

Combination of `K` (White kingside), `Q` (White queenside), `k` (Black kingside), `q` (Black queenside), or `-` (no castling available).

Example: `KQkq` = all castling available, `Kq` = White kingside + Black queenside only.

### Field 4: En Passant Target Square

If the last move was a double pawn push, this is the square behind the pawn (e.g., `e3` after White plays e2-e4). Otherwise `-`.

### Field 5: Halfmove Clock

Number of halfmoves since the last pawn move or capture (for the fifty-move rule). Resets to 0 on pawn move or capture.

### Field 6: Fullmove Number

The current move number, starting at 1, incremented after Black moves.

---

## Common Starting Positions

### Starting Position
```
rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1
```

### After 1. e4
```
rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
```

### After 1. e4 e5
```
rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq e6 0 2
```

### Sicilian Defense after 1. e4 c5
```
rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2
```

### Ruy Lopez (Spanish) after 1. e4 e5 2. Nf3 Nc6 3. Bb5
```
r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3
```

### French Defense after 1. e4 e6
```
rnbqkbnr/pppp1ppp/4p3/8/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2
```

### Endgame: King and Rook vs King
```
8/8/8/8/8/8/8/R3K2k w Q - 0 1
```

### Mate in 1 (White to move): Rh8# (UCI `h1h8`)
```
k7/8/1K6/8/8/8/8/7R w - - 0 1
```

---

## How to Get a FEN from Chess Sites

**Lichess:**
- During a game or in the Analysis Board: click the ← gear/tools icon, then "FEN & PGN"
- Or use keyboard shortcut: position board, click "Share & export" → copy FEN

**Chess.com:**
- In Analysis: click "Share" → "Copy FEN"
- Via the menu: Game Review → board position → three dots → Copy FEN

**Chess GUI software (Arena, Chessbase, etc.):**
- Usually under Edit → Copy Position as FEN or similar

---

## Validating a FEN

A valid FEN must have:
1. Exactly 6 space-separated fields
2. Piece placement with exactly 8 ranks (7 slashes)
3. Each rank sums to exactly 8 (pieces + empty squares)
4. Exactly one White king (`K`) and one Black king (`k`)
5. Active color is `w` or `b`
6. En passant square is `-` or a valid square (e.g., `e3`, `e6`)

Common errors:
- Forgetting the half/fullmove fields (fields 5 and 6) — Stockfish will reject these
- Using wrong case for pieces (`p` vs `P`)
- Encoding errors from copy-paste (spaces replaced with `%20` in some URLs)

---

## Minimal FEN (3 fields)

Some tools accept a 3-field FEN (piece placement + color + castling). Stockfish requires all 6 fields. If you have a partial FEN, append `- 0 1` for reasonable defaults:

```python
fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq"
full_fen = fen + " - 0 1"  # Add en passant + move counters
```

---

## UCI Move Notation vs SAN

Chess notation comes in two forms:

| Notation | Example | Used by |
|---|---|---|
| SAN (Standard Algebraic) | `Nf3`, `e4`, `O-O`, `exd5`, `e8=Q` | PGN files, chess books, people |
| UCI Long Algebraic | `g1f3`, `e2e4`, `e1g1`, `e4d5`, `e7e8q` | Stockfish, all UCI engines |

SAN depends on the position: the source square is implied, and case never encodes
color (`O-O` is kingside castling for whichever side is to move; piece letters are
always uppercase, pawn files lowercase). Converting SAN to UCI by hand is
error-prone, so let python-chess do it:

- `analyze.py --san-moves "e4 e5 Nf3"` converts a SAN sequence (from startpos or `--fen`).
- `validate_move.py --fen "<FEN>" --san "O-O"` checks one SAN move and prints its UCI form.

Both must run under `~/.claude/skills/stockfish/.venv/bin/python`.

UCI forms worth knowing when reading engine output:

| UCI | Meaning |
|---|---|
| `e1g1` / `e1c1` | White castles kingside / queenside |
| `e8g8` / `e8c8` | Black castles kingside / queenside |
| `e7e8q` | Pawn promotes to queen (`n`, `b`, `r` for underpromotion) |

---

## Move Validation Outcomes (`validate_move.py`)

| Error | Exit | Meaning |
|---|---|---|
| (none, `LEGAL`) | 0 | Move is legal in the position |
| `illegal_move` | 1 | Move parses but is not legal in this position |
| `ambiguous_san` | 1 | SAN matches more than one legal move (add file/rank, e.g. `Nbd2`) |
| `invalid_fen` | 2 | FEN cannot be parsed into a board |
| `invalid_uci` | 2 | UCI text is malformed (wrong squares/format) |
| `invalid_san` | 2 | SAN text is malformed |

Legality is judged in the exact position the FEN describes, including side to move,
castling rights, and en passant square.

---

## Authorship

- Human author: Mark Castelluccio
- AI assistance: Claude (Claude Code)
- AI assistance (validation outcomes, from chess-move-validator): GPT-5.3-Codex (GitHub Copilot)
