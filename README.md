# Stockfish — Claude Code Skill

A [Claude Code](https://claude.ai/claude-code) skill that lets you analyze chess positions using a locally installed [Stockfish](https://stockfishchess.org/) engine.

## What it does

Ask Claude to analyze any chess position and it will invoke Stockfish via the UCI protocol, returning:
- Best move recommendation with evaluation score
- Top N candidate lines (MultiPV)
- Mate-in-N detection
- Support for FEN strings and SAN or UCI move sequences
- Move legality checks ("is Nf3 legal here?") via python-chess

## Requirements

- [Claude Code](https://claude.ai/claude-code) CLI installed
- Stockfish installed locally:
  - macOS: `brew install stockfish`
  - Linux: `sudo apt install stockfish` or `sudo dnf install stockfish`
  - Custom path: set `STOCKFISH_PATH=/path/to/stockfish`

## Installation

```bash
# Clone the repo
git clone https://github.com/robominds/stockfish-skill.git

# Install the skill
cp -r stockfish-skill/stockfish ~/.claude/skills/stockfish

# Create the skill's Python venv with python-chess (needed for SAN input and legality checks)
stockfish-skill/stockfish/install.sh
```

Then start a new Claude Code session — the skill will be available automatically.

## Usage

Once installed, just ask Claude about chess positions:

```
Analyze this position: rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1
```

```
What's the best move after 1. e4 e5 2. Nf3 Nc6 3. Bb5?
```

```
/stockfish analyze e2e4 e7e5 g1f3 b8c6 f1b5
```

```
Is O-O legal for Black in r3k2r/8/8/8/8/8/8/R3K2R b KQkq - 0 1?
```

Under the hood, SAN is converted to UCI by python-chess
(`analyze.py --san-moves "e4 e5 Nf3"`, `validate_move.py --fen "<FEN>" --san Nf3`),
never translated by hand.

You can also invoke it explicitly with `/stockfish`.

## Skill structure

```
stockfish/
├── SKILL.md                  # Claude Code skill definition
├── install.sh                # Creates ~/.claude/skills/stockfish/.venv
├── requirements.txt          # python-chess
├── scripts/
│   ├── analyze.py            # UCI protocol wrapper (all analysis modes)
│   ├── validate_move.py      # Move legality check (UCI or SAN)
│   └── find_stockfish.py     # Binary discovery diagnostic
└── references/
    ├── uci-protocol.md       # Full UCI command reference
    └── fen-notation.md       # FEN format guide, SAN vs UCI, validation outcomes
```

## Analysis options

| Mode | Description |
|---|---|
| `multipv` (default) | Show top N candidate lines |
| `best-move` | Single best move + score |
| `evaluate` | Position evaluation only |

Default depth: 18 (~1–3 seconds). Configurable via `--depth` or `--movetime`.

## License

MIT

## Authors

- Mark Castelluccio
- [Claude Sonnet 4.6](https://www.anthropic.com/claude) (Anthropic) — AI pair programmer
- GPT-5.3-Codex (GitHub Copilot) — original move validator (merged from chess-move-validator)
- Claude (Claude Code) — validator merge and SAN support
