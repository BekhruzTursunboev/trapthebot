# Replication Instructions

Trap the Bot, Holiday Edition. Bekhruz Tursunbaev, INFOSCI 102.

## Tested environment

Verified on December 9, 2026:

| Item | Tested value |
| --- | --- |
| Operating system | macOS 26.7.1, Apple Silicon arm64 |
| Processor and memory | Apple M4, 16 GiB |
| Python | 3.14.7 |
| Tk | 9.0.4 |
| Packages outside the standard library | None |

No GPU is needed. Other operating systems and Python/Tk versions have not
been tested for this submission. A graphical desktop is required.

## 1. Check Python and Tkinter

```sh
python3 --version
python3 -c "import tkinter as tk; root = tk.Tk(); print(root.tk.call('info', 'patchlevel')); root.destroy()"
```

The tested setup prints Python 3.14.7 and Tk 9.0.4. No third-party package
installation is needed: the game uses `pathlib`, `tkinter`, `shutil`,
`subprocess`, and its own `levels.py` and `music.py`.
The tests also use the standard library.
Music playback uses the macOS built-in `afplay` command. If it is unavailable,
the game remains playable without music.

If Python or Tkinter is missing, obtain a desktop Python installer from
[python.org](https://www.python.org/downloads/). On macOS or Windows, run it
and include Tcl/Tk support. Re-run the checks above. On Windows, replace
`python3` with `python` if needed. On Linux, install your distribution's
Python and Tkinter packages, then run the same checks. Installer versions
on those platforms may differ from the tested Mac.

## 2. Get the project

On the public repository page, choose **Code**, then **Download ZIP**.
Extract it and open a terminal in the extracted folder. Keep these together:

```text
trap_the_bot.py
levels.py
music.py
assets/
    robot_ready.png
    robot_running.png
    robot_win.png
    robot_ready_large.png
    robot_running_large.png
    robot_win_large.png
    christmas_background.png
    christmas_santa.png
    christmas_run_button.png
    christmas_music.wav
```

No dataset, model weights, credentials, API, or configuration download is
needed. All maps and runtime artwork are supplied. The game does not call AI
when it runs.

## 3. Launch

```sh
python3 trap_the_bot.py
```

A window titled **Trap the Bot - Holiday Edition** opens on level 1. Expect
a 12 by 12 grid, Santa Bot at the upper-left, gray walls, and a green exit at
the lower-right. A fresh game shows 5 gifts available, a target of 4 extra
steps, and an original/current route of 22 steps.

On macOS, `demo/Start Demo.command` is an optional double-click launcher.
If it cannot be opened, use the Python command above.

## 4. Verify a complete round

1. Without adding gifts, press **Run Bot**. The bot takes 22 moves and scores 0.
2. Press **Reset Board**.
3. Place a gift at row 9, column 7, counting from 1 at the top-left.
   The Python coordinate is `(8, 6)`.
4. The preview shows **Current: 26 steps** and **Extra steps: 4**.
5. Press **Run Bot**. After the bot reaches the exit, level 2 unlocks.
6. Switch to level 2 and back. The gift remains during this session.
7. Close and reopen the game. The best score/unlock remain, while walls reset.

Click the start, exit, or a gray wall to see a protected-cell message.
Undo reverses one edit. Slow/Normal/Fast changes the animation speed.
Reset stops an animation. Interrupted runs do not record a new best score.

## 5. Run checks

```sh
python3 -m unittest -v
```

Expected: **Ran 33 tests**, followed by **OK**. GUI tests use real Tkinter
widgets and timers, so they require a graphical session. For model/file tests:

```sh
python3 -m unittest -v test_trap_the_bot
```

Expected: **Ran 18 tests**, followed by **OK**. Tests use temporary score
files and do not change real game progress.

The six music-control tests use mock players, so they do not play sound:

```sh
python3 -m unittest -v test_music
```

## Save files and troubleshooting

`scores.txt` is created beside the main file after an improved completed run.
It has one integer per level. `-1` means unplayed. It is excluded from the
repository so other people start fresh.

To start fresh, close the game and rename `scores.txt` to `scores_backup.txt`.
Reset Board keeps best scores. A damaged or unreadable save produces a message
and fresh scores. A write error keeps the game playable but prevents progress
from persisting after closing. Run from an extracted, writable folder.

If artwork is missing, the game draws a simple robot face. Restore `assets/`
for the intended holiday appearance.

The `demo` folder is optional and is not imported by the game. PowerPoint
and PDF copies of the presentation are provided. The generated pictures are
included, so their generation tools and Pillow are not gameplay dependencies.
