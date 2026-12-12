# Trap the Bot

By Bekhruz Tursunbaev, INFOSCI 102.

I wanted a game classmates could try quickly and replay to beat their score.
Players place gift walls to make Santa Bot take a longer route to the exit.
The exit has to stay open. I chose a Christmas theme for the showcase.

## Start here

| What you need | File |
| --- | --- |
| Setup, tested versions, and a complete example | [Replication Instructions](REPLICATION.md) |
| AI contributions and outside sources | [AI Use and External Resources Disclosure](RESOURCES.md) |
| Algorithm and class explanations | [Code guide](docs/CODE_GUIDE.md) |
| Slides, handouts, and demo notes | [Demo materials](demo/README.md) |

## Run

Download and extract the repository ZIP. Open a terminal in that folder:

```sh
python3 trap_the_bot.py
```

You need desktop Python 3 with Tkinter. No pip packages or internet connection
are needed. Keep the Python files and `assets/` together. The tested setup
and troubleshooting steps are in [REPLICATION.md](REPLICATION.md).

![Trap the Bot game window](showcase.png)

## Play

1. Click an empty cell to add a gift; click it again to remove it.
2. Check **Extra steps** to see whether the gift helped.
3. Press **Run Bot** and let the bot reach the exit.
4. Meet the target to unlock the next level.

Score = current shortest route minus the original shortest route, in moves.
On Level 1, a gift at row 9, column 7 changes 22 moves to 26: **4 extra steps**.
The preview does not save a score or unlock a level; a completed run does.

| Level | Gift limit | Target extra steps |
| --- | ---: | ---: |
| First Detour | 5 | 4 |
| Cross the Gaps | 7 | 10 |
| The Long Way Home | 10 | 18 |

The start, exit, and gray walls are protected. Gifts that seal the exit are
rejected. **Undo** reverses an edit; **Reset Board** clears gifts. **Hint**
tries one added gift at a time and can miss useful combinations.

Best scores stay in `scores.txt`; gift layouts last for the session.
**Full Screen / F11** expands the window; **Esc** returns. Music is optional
and uses the built-in macOS player. Windows and Linux are untested.

## Code and checks

| File or folder | Purpose |
| --- | --- |
| [trap_the_bot.py](trap_the_bot.py) | BFS route search, board rules, and Tkinter window |
| [levels.py](levels.py) | Three level maps, gift limits, and targets |
| [music.py](music.py) | Optional background music |
| `test_*.py` | Tests for the rules, interface, and music controls |
| [assets/](assets/) | Images, audio, and their source notes |
| [docs/](docs/) | Code explanations |
| [demo/](demo/README.md) | Presentation and print materials |

Inputs are clicks, buttons, maps, and saved scores. The program checks moves,
uses BFS to find routes, compares hints, and calculates scores. Outputs are
the board, animated bot, feedback, best scores, and unlocked levels.

```sh
python3 -m unittest -v
```

Expected: **33 tests, OK**. Interface tests need a graphical desktop.

## AI help and sources

I used Codex for algorithm brainstorming, Tkinter research, program structure,
coding help, debugging, tests, and explanatory notes. I used OpenAI image
generation for the robot faces, Santa, backgrounds, and showcase artwork.

The separate [AI Use and External Resources Disclosure](RESOURCES.md)
explains these contributions and links to the sources.
