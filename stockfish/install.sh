#!/usr/bin/env bash
# Create the Python venv (with python-chess) used by the stockfish skill.
# Authorship: Mark Castelluccio (human author); Claude (Claude Code) assisted.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${HOME}/.claude/skills/stockfish"
VENV_DIR="${TARGET_DIR}/.venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"

mkdir -p "$TARGET_DIR"
"$PYTHON_BIN" -m venv "$VENV_DIR"
"$VENV_DIR/bin/python" -m pip install --quiet --upgrade pip
"$VENV_DIR/bin/python" -m pip install --quiet -r "$SCRIPT_DIR/requirements.txt"
"$VENV_DIR/bin/python" -c "import chess; print('python-chess', chess.__version__, 'installed in $VENV_DIR')"
