#!/bin/zsh
# Open the game from the project folder, wherever it was extracted.
cd "$(dirname "$0")/.." || exit 1
python3 trap_the_bot.py
