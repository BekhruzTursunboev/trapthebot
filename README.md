# Trap the Bot

By Bekhruz Tursunbaev, INFOSCI 102.

Trap the Bot is the Christmas puzzle game I prepared for classmates to try
at my INFOSCI 102 showcase. Place gift walls to make Santa Bot take a longer route to the exit.
The bot always follows a shortest route, so your walls have to create a real
detour. You have a limited number of gifts and must leave the exit reachable.
Three levels, hints, undo, and saved best scores let you keep trying new layouts.

![Trap the Bot game window](showcase.png)

## Run

Download the repository ZIP, extract it, and open a terminal in that folder.
Use Python 3 with Tkinter. No pip packages, accounts, API keys, or internet
connection are needed to play.

```sh
python3 trap_the_bot.py
```

On Windows, use `python trap_the_bot.py` if that is your Python command.
Keep `levels.py`, `music.py`, and `assets/` beside the main file.
Use **Full Screen** or **F11** for the showcase. Press **Esc** to return to the window.
On macOS, quiet background music starts automatically. Use **Music: on/off**
to mute it. Other systems can play the game silently.
[Full setup and verification instructions](REPLICATION.md).

## Play

1. Click a white cell to add a gift. Click an orange gift to remove it.
2. Watch **Extra steps** update as you edit.
3. Press **Run Bot** to animate the route and record your score.
4. Reach the target to unlock the next level.

Score = current shortest-route steps − original shortest-route steps.
For example, a change from 22 to 26 steps earns 4 points.

For a quick check on a fresh Level 1 board, place one gift at row 9, column 7,
counting from one. The preview changes from 22 to 26 moves. Finish **Run Bot**
to record the four extra steps and unlock Level 2.

Gray walls, the start, and the exit are fixed. A gift that blocks every route
is rejected. **Undo** reverses your last edit. **Reset Board** stops the bot
and clears gifts on that level. **Hint** suggests one useful added wall.
It cannot solve combinations or recommend moving a wall.

| Level | Gift budget | Target extra steps |
| --- | ---: | ---: |
| First Detour | 5 | 4 |
| Cross the Gaps | 7 | 10 |
| The Long Way Home | 10 | 18 |

Layouts stay in memory when you switch levels. Best scores persist in
`scores.txt` between launches. Wall layouts do not persist between launches.
A preview alone does not save a best score or unlock a level.

## Inputs and outputs

- Inputs: mouse clicks, button presses, level maps, and saved scores.
- Processing: wall validation, breadth-first search, hint comparison, scoring.
- Outputs: the grid, animated route, feedback, unlocked levels, score file.

## Code and checks

`shortest_path` implements breadth-first search with a list and a parent
dictionary. `MazeBoard` owns the rules. `GameWindow` owns drawing and events.
The bot moves horizontally or vertically, with every move costing one step.
Small methods separate the header, controls, navigation, grid cells, and robot.
The code uses the functions, classes, loops, containers, and Tkinter callbacks
used in class, including f-strings for display text.
The optional audio helper uses the standard library to launch macOS's player.
The three runtime files contain 705 nonblank lines of code, excluding
comments and docstrings. Test code is separate.

```sh
python3 -m unittest -v
```

The 33 tests cover routes, invalid moves, hints, saved scores, mouse bindings,
timer cancellation, level progress, score previews, and music controls.
See [the code guide](CODE_GUIDE.md) for the algorithm and each method.
The [syntax walkthrough](READING_THE_CODE.md) explains the individual Python
expressions and Tkinter options.

## Documentation and demo

- [Replication Instructions](REPLICATION.md)
- [AI use and external resources](RESOURCES.md)
- [Demo plan and speaking notes](demo/DEMO_SCRIPT.md)
- [Demo slides](demo/Trap_the_Bot_Demo.pptx) and [PDF backup](demo/Trap_the_Bot_Demo.pdf)
- [Print-ready demo table pack](demo/booth/PRINT_THIS_Demo_Table_Pack.pdf) and [printing guide](demo/booth/PRINT_GUIDE.txt)

## AI help

I used Codex to explore Tkinter's Canvas, PhotoImage, mouse events, and timers,
and to plan the program structure. It also helped with Python implementation,
debugging, tests, and documentation. AI image generation made the robot faces,
Santa, backgrounds, and showcase artwork. [Details and sources](RESOURCES.md).
