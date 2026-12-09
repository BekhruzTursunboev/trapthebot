# Trap the Bot

By Bekhruz Tursunbaev, INFOSCI 102.

For this project, I wanted a game classmates could try quickly and replay to
beat their score. In Trap the Bot, players place gift walls to make Santa
Bot take a longer route to the exit. The exit has to stay open. I used a
Christmas theme for the showcase.

![Trap the Bot game window](showcase.png)

## Run the game

Download and extract the ZIP. Open a terminal in the project folder and run:

```sh
python3 trap_the_bot.py
```

You need Python 3 with Tkinter. No extra Python packages or internet connection
are needed. Keep the Python files and `assets` folder together.
See [setup instructions](REPLICATION.md) if you need help.

## How to play

1. Click an empty cell to add a gift. Click the gift again to remove it.
2. Check **Extra steps** to see whether the gift helped.
3. Press **Run Bot** and let the bot reach the exit.
4. Meet the target to unlock the next level.

Your score is the extra moves compared with the original shortest route.
For example, one gift at row 9, column 7 on Level 1 changes 22 moves to 26.
That gives **4 extra steps**. The score preview alone does not unlock a level.

| Level | Gifts | Target extra steps |
| --- | ---: | ---: |
| First Detour | 5 | 4 |
| Cross the Gaps | 7 | 10 |
| The Long Way Home | 10 | 18 |

Gray walls, S, and E cannot be changed. The game rejects gifts that block
every route. **Undo** reverses one edit. **Reset Board** clears the gifts.
**Hint** checks one added gift at a time, so it can miss useful combinations.

Best scores are saved in `scores.txt`. Gift layouts last for the current
session. **Full Screen** or **F11** expands the window; **Esc** returns.
On macOS, **Music: on/off** controls the Jingle Bells loop.

## How the code works

The main code is in `trap_the_bot.py`. `MazeBoard` checks the rules, and
`GameWindow` handles the window and buttons. `shortest_path` uses
breadth-first search (BFS) to find the route. The maps are in `levels.py`,
and music is in `music.py`.

- Inputs: clicks, buttons, level maps, and saved scores.
- Processing: check the walls, find routes, compare hints, and calculate scores.
- Outputs: the board, moving bot, messages, scores, and unlocked levels.

Run the tests with:

```sh
python3 -m unittest -v
```

Expected: **33 tests, OK**. These check the rules, routes, hints, undo,
scoring, level progress, animation, and music controls.

More detail is in the [code guide](CODE_GUIDE.md). The [slides](demo/Trap_the_Bot_Demo.pptx)
and [print pack](demo/booth/PRINT_THIS_Demo_Table_Pack.pdf) are in `demo`.

## AI help and sources

I used Codex for Tkinter research and program structure, with help on code,
debugging, tests, and notes. I used AI image generation for the robot faces,
Santa, backgrounds, and showcase artwork. See the [full disclosure](RESOURCES.md).
