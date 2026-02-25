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

### Mate in 1 (White to move): Rb1-b8#
```
k7/8/8/8/8/8/R7/1R5K w - - 0 1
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
| SAN (Standard Algebraic) | `Nf3`, `e4`, `O-O`, `exd5` | PGN files, chess books |
| UCI Long Algebraic | `g1f3`, `e2e4`, `e1g1`, `e4d5` | Stockfish, all UCI engines |

When passing moves to `analyze.py --moves`, use **UCI long algebraic**.

### SAN to UCI Conversion

| SAN | UCI | Notes |
|---|---|---|
| `e4` | `e2e4` | Pawn — include source rank |
| `Nf3` | `g1f3` | Knight — include full source square |
| `Bb5` | `f1b5` | Bishop — include full source square |
| `O-O` | `e1g1` | White kingside castle |
| `O-O-O` | `e1c1` | White queenside castle |
| `o-o` | `e8g8` | Black kingside castle |
| `o-o-o` | `e8c8` | Black queenside castle |
| `exd5` | `e4d5` | Capture — include source file + rank |
| `e8=Q` | `e7e8q` | Promotion — append piece letter |

When translating ambiguous SAN (multiple pieces can reach the same square), determine the source square from the board position context.
