# UCI Protocol Reference

Universal Chess Interface (UCI) is the standard protocol for communicating with chess engines like Stockfish. The engine runs as a subprocess; the GUI (or script) sends commands to stdin and reads responses from stdout.

---

## Initialization Sequence

```
GUI → engine:  uci
engine → GUI:  id name Stockfish 17
engine → GUI:  id author ...
engine → GUI:  option name MultiPV type spin default 1 min 1 max 500
engine → GUI:  option name Threads type spin default 1 min 1 max 1024
engine → GUI:  option name Hash type spin default 16 min 1 max 33554432
engine → GUI:  ... (other options)
engine → GUI:  uciok

GUI → engine:  isready
engine → GUI:  readyok
```

After `readyok`, the engine is ready to receive position and go commands.

---

## Core Commands (GUI → Engine)

| Command | Description |
|---|---|
| `uci` | Begin UCI handshake. Engine responds with `id` lines and `uciok`. |
| `isready` | Ping the engine. Engine responds with `readyok` when ready. |
| `setoption name <Name> value <Value>` | Set an engine option before analysis. |
| `ucinewgame` | Notify the engine of a new game (clears hash tables). |
| `position fen <FEN>` | Set position from a FEN string. |
| `position startpos` | Set position to the starting position. |
| `position startpos moves e2e4 e7e5` | Set starting position then apply moves. |
| `position fen <FEN> moves <moves>` | Set FEN then apply moves. |
| `go depth <N>` | Search to depth N. |
| `go movetime <ms>` | Search for exactly N milliseconds. |
| `go infinite` | Search indefinitely until `stop`. |
| `go wtime <ms> btime <ms>` | Search with clock times (for game play). |
| `stop` | Stop the current search. Engine responds with `bestmove`. |
| `quit` | Exit the engine process. |

---

## `go` Subcommands

Multiple subcommands can be combined on one `go` line:

```
go depth 20 movetime 5000 searchmoves e2e4 d2d4
```

| Subcommand | Description |
|---|---|
| `depth <N>` | Stop at ply depth N. |
| `movetime <ms>` | Stop after N milliseconds. |
| `infinite` | Search until `stop`. |
| `nodes <N>` | Stop after N nodes searched. |
| `mate <N>` | Search for mate in N moves only. |
| `searchmoves <moves>` | Restrict analysis to these root moves only. |
| `wtime <ms>` | White's remaining clock time. |
| `btime <ms>` | Black's remaining clock time. |
| `winc <ms>` | White's increment per move. |
| `binc <ms>` | Black's increment per move. |
| `movestogo <N>` | Moves until next time control. |

---

## Engine Responses

### `info` Lines

During search, the engine emits `info` lines with search progress:

```
info depth 18 seldepth 27 multipv 1 score cp 17 nodes 8432190 nps 3456789 time 2440 pv e7e5 g1f3 b8c6 f1b5 a7a6
```

| Field | Description |
|---|---|
| `depth <N>` | Current search depth in plies. |
| `seldepth <N>` | Selective search depth (with extensions). |
| `multipv <N>` | Which MultiPV line this is (1 = best). |
| `score cp <N>` | Score in centipawns (from the side to move's perspective). +100 = 1 pawn advantage. |
| `score mate <N>` | Forced mate in N moves. Positive = current side wins, negative = current side is mated. |
| `lowerbound` / `upperbound` | Score is a bound, not exact. |
| `nodes <N>` | Nodes searched so far. |
| `nps <N>` | Nodes per second. |
| `time <ms>` | Time elapsed in milliseconds. |
| `pv <moves>` | Principal variation (best line), space-separated UCI moves. |
| `currmove <move>` | Move currently being searched at root. |
| `currmovenumber <N>` | Index of current root move being searched. |
| `hashfull <N>` | Hash table usage in permills (1000 = full). |

### `bestmove` Line

Emitted when the engine finishes searching:

```
bestmove e2e4 ponder e7e5
```

| Part | Description |
|---|---|
| `bestmove <move>` | The recommended move in UCI notation. |
| `ponder <move>` | The expected opponent response (for pondering). |
| `bestmove (none)` | No legal moves (checkmate or stalemate). |

---

## Common Options (via `setoption`)

| Option | Type | Default | Description |
|---|---|---|---|
| `MultiPV` | spin | 1 | Number of top moves to report. Set to 3–5 for analysis. |
| `Threads` | spin | 1 | CPU threads to use. Set to number of CPU cores. |
| `Hash` | spin | 16 | Hash table size in MB. Larger = better for long searches. |
| `Ponder` | check | false | Enable pondering (thinking on opponent's time). |
| `UCI_LimitStrength` | check | false | Enable strength limiting. |
| `UCI_Elo` | spin | 1320 | Target ELO when strength limiting is on. |
| `Contempt` | spin | 24 | Willingness to accept draws. Higher = more aggressive. |
| `Analysis Contempt` | combo | Both | Which side's contempt to apply in analysis. |

Example:
```
setoption name MultiPV value 3
setoption name Threads value 4
setoption name Hash value 256
```

---

## Move Notation (UCI Long Algebraic)

Moves are represented as source square + destination square:

| Type | Example | Meaning |
|---|---|---|
| Normal | `e2e4` | Pawn from e2 to e4 |
| Normal | `g1f3` | Knight from g1 to f3 |
| Castling (kingside) | `e1g1` | White kingside castle |
| Castling (queenside) | `e1c1` | White queenside castle |
| Promotion | `e7e8q` | Pawn promotes to queen |
| Promotion | `a7a8n` | Pawn promotes to knight |

Squares: files a–h (left to right), ranks 1–8 (White's side = 1).

---

## Score Interpretation

Stockfish scores are **from the perspective of the side to move**:
- `score cp 50` when White is to move → White is +0.50 pawns ahead
- `score cp 50` when Black is to move → Black is +0.50 pawns ahead (i.e., White is –0.50)

To normalise to White's perspective: multiply by –1 when Black is to move.

| Score (White's perspective) | Meaning |
|---|---|
| 0.00 | Equal position |
| ±0.1–0.3 | Slight advantage |
| ±0.5–1.0 | Clear advantage |
| ±1.5–2.5 | Significant advantage |
| ±3.0+ | Winning advantage |
| `mate +N` | White can force checkmate in N moves |
| `mate -N` | Black can force checkmate in N moves |

---

## Troubleshooting

**Engine hangs after `go`**: Send `stop` command. Check that the `bestmove` sentinel is being waited for properly.

**Unexpected `uciok` timeout**: Engine may not have received the `uci` command. Ensure stdin is flushed immediately after writing.

**`bestmove (none)`**: The position is either checkmate or stalemate. No moves are available.

**Score flips unexpectedly**: Remember scores are from the side-to-move's perspective; normalise when displaying from White's perspective.

**High CPU usage**: Set `Threads` to fewer cores, or use `movetime` to cap analysis time.
