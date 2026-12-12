# Reading the Python line by line

Use this beside [trap_the_bot.py](../trap_the_bot.py) and
[levels.py](../levels.py). The [code guide](CODE_GUIDE.md) explains
what each function does. This file explains the syntax and library calls
inside those functions. Blank lines separate related pieces of code.

## Imports and file paths

```python
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from levels import LEVELS
```

`Path` works with file paths. `tk` is a short name for Tkinter. `messagebox`
opens the rules popup. `LEVELS` comes from the project's own `levels.py`.

`Path(__file__).with_name("scores.txt")` means the score file next to this
Python file. `__file__` is the running file's path. `with_name` replaces its
last filename. In the image loader, `folder / filename` joins path components.
Here `/` joins paths because the left side is a `Path` object.

## Cell coordinates and unpacking

```python
cell = (row, col)
row, col = cell
```

The first line makes a two-item tuple. The second reads its items into two
names. A cell such as `(8, 6)` means row 8, column 6 when counting from zero.
`for row, col in self.fixed_walls` reads one stored pair on each repetition.

`inside_board(size, cell)` unpacks a cell into its row and column and checks
both coordinates. BFS calls it for the endpoints and neighboring cells.

```python
0 <= row < size
```

This checks that the row is at least zero and less than the number of rows.
The same check applies to columns. `not (...)` reverses the result.
`and` requires both conditions. `or` accepts either condition.

## Lists, sets, and dictionaries in this game

| Code | Meaning here |
| --- | --- |
| `waiting = [start]` | Start a list containing the start cell. |
| `waiting[index]` | Read the cell at this position in the waiting list. |
| `index += 1` | Advance to the next position. Same as `index = index + 1`. |
| `waiting.append(cell)` | Put a newly discovered cell at the end. |
| `previous = {start: None}` | Make a dictionary; the start has no parent. |
| `previous[cell] = current` | Remember which cell led to this neighbor. |
| `cell not in previous` | Check that BFS has not already discovered the cell. |
| `walls = set()` | Create an empty set of blocked cell coordinates. |
| `walls.add(cell)` | Mark this cell as blocked. |
| `player_walls.remove(cell)` | Remove a gift already known to be present. |
| `fixed_walls.copy()` | Make a separate set that can be edited safely. |
| `walls.update(player_walls)` | Add all gift cells to the copied fixed walls. |
| `changes.append(cell)` | Record a successful wall edit. |
| `changes.pop()` | Remove and return the most recent recorded edit. |
| `player_walls.clear()` | Empty the gift set. |
| `self.boards[number]` | Look up the saved board object for this level number. |

`set(fixed_walls)` in the constructor makes a separate copy. A caller changing
their own wall set later cannot silently change the board.
Index `[0]` reads the first item of a sequence; `[-1]` reads the last.

## Following BFS one statement at a time

1. `for cell in [start, goal]` checks both endpoints using `inside_board`.
2. The boundary and wall checks return `None` for an invalid endpoint.
3. `waiting` begins with the start. `previous` begins with its parent `None`.
4. `index = 0` points at the first waiting cell.
5. `while index < len(waiting)` continues while an unchecked cell remains.
6. `current = waiting[index]` reads that cell, then `index += 1` advances.
7. If it is the exit, make an empty `route` list.
8. Append the current cell and follow `previous[current]` repeatedly.
9. `while current is not None` stops when the parent of the start is reached.
10. `route.reverse()` changes the backward route into start-to-exit order.
11. Otherwise, unpack the current cell into its row and column.
12. `neighbors` lists the cells above, right, below, and left.
13. For each neighbor, check bounds, walls, and whether it was discovered.
14. Record its parent and add it to `waiting` if all checks pass.
15. The final `return None` runs if the waiting list ends without an exit.

`None` means there is no route or no parent, depending on the variable.
It is different from an empty list. `is None` checks specifically for that value.

In `find_hint`, `continue` skips the rest of the current loop repetition.
The loop uses it to skip protected cells and candidate walls that seal the exit.
It then checks the next cell without another layer of nested `if` statements.

## Route lengths and slices

```python
steps = len(route) - 1
trail = self.route[:self.step_index + 1]
```

Two cells need one move, so the number of moves is one less than the number
of cells. The slice starts at the beginning and stops before `step_index + 1`.
It therefore includes the current cell and every earlier route cell.

`len(self.find_route()) - 1` first calls `find_route`, then counts the returned
cells, then subtracts one. `current_steps` in the hint method uses that value.

## Reading the level data

`LEVELS` is a list. Each `{...}` entry is a dictionary describing one level.
`name` is its title, `wall_limit` is its gift budget, `target` is the score
needed to pass, and `map` is a list of row strings.

`level["map"][row][col]` means: get the map list, get its row string, then
read the character in that column. A `#` creates a wall; `.` leaves a cell open.
The map constructor checks row lengths and rejects other characters.

## Classes and stored values

`class MazeBoard` defines a kind of object. `MazeBoard(...)` makes one board.
`__init__` runs when it is created. `self.size` and `self.player_walls` belong
to that board. Another board has its own values.

`fixed_walls=None` is a default argument. When no wall collection is supplied,
the constructor creates a fresh set. `type(size) is not int` rejects a board
size that is not an integer. `True` and `False` represent yes/no results.

`GameWindow.CELL` is 36, the width and height of a cell in Tkinter coordinates.
`BACKGROUND` is a hexadecimal color. `#811f32` gives the window its red color;
`PANEL` uses `#fff9ef` for cream panels.
These values are written once on the class and read through `self`.

## Invalid moves and files

`raise ValueError("...")` stops the current operation with an explanation.
The click handler's `try` asks the board to change a wall. Its
`except ValueError as error` catches a rejected move and displays `str(error)`.
`return` then ends that handler without redrawing a changed board.

The wall method edits `candidate`, a copied set, before adding a real gift.
A failed BFS rejects that candidate. `changes.append(cell)` happens only after
a successful addition or removal, so Undo never reverses a rejected move.

```python
with open(filename, "r") as file:
    lines = file.read().splitlines()
```

Open the score file for reading and call it `file`. Read its contents and
split them into lines. Leaving the indented `with` block closes the file.
`"w"` opens a file for writing and replaces its previous contents.

`int(line)` converts saved text to a number. `str(score)` converts a number
to displayable text. `"\n"` is a newline. `file.write(...)` writes that text.
`[-1] * len(LEVELS)` makes one unplayed score for each level.

The interface uses f-strings to place values inside text. For example,
`f"Current: {steps} steps"` becomes `"Current: 26 steps"` when `steps` is 26.
Python evaluates the expression inside each pair of braces and inserts it.
This is the same string syntax used in the class animation and recursion demos.

`except FileNotFoundError` handles a missing save. `except (OSError, ValueError)`
handles a read problem or invalid score data. Saving returns `False` for a
write error, allowing the caller to show feedback and keep the game running.

`return scores, ""` returns a pair of values. In
`self.best_scores, warning = load_scores(...)`, the left-hand names receive
those two values.

## Creating widgets, then placing them

```python
title_label = tk.Label(self.root, text="Trap the Bot")
title_label.pack()
```

The first statement creates a label inside the main window and stores it in
`title_label`. The second asks Tkinter to place it. The actual title also
sets a font and colors. The buttons and other labels follow the same pattern.

`Frame` groups widgets. `Label` displays text or an image. `Button` calls a
method when clicked. `Canvas` draws the grid. `OptionMenu` offers speed choices.

`pack` arranges widgets one after another. `grid` places them in numbered rows
and columns. The outer window uses `pack`; the board/controls frame uses
`grid`; each group of children has its own layout.

`build_window` calls `build_header`, `build_controls`, and `build_footer` to
assemble those parts. `build_controls` calls `build_buttons` for the four
game buttons. These are ordinary method calls. Each method creates widgets
inside the parent frame it receives.

| Argument or call | Why the game uses it |
| --- | --- |
| First argument, such as `controls` | Put this widget inside the named parent. |
| `bg`, `fg` | Set background and text colors. |
| `font=("Arial", 25, "bold")` | Choose family, size, and bold text. |
| `textvariable=self.wall_text` | Display the current value held by this `StringVar`. |
| `tk.StringVar()` | Create a text value that Tkinter can watch. |
| `.set(...)`, `.get()` | Update or read a `StringVar`. |
| `padx`, `pady` | Add horizontal or vertical space around the widget. |
| `pady=(14, 3)` | Leave 14 units above and 3 below. |
| `fill="x"` | Let the widget fill its available horizontal space. |
| `side="left"` | Pack navigation buttons beside each other. |
| `row`, `column` | Choose a grid position within that parent frame. |
| `sticky="n"` | Keep the canvas or controls at the top of its grid area. |
| `anchor="w"` | Align content with the left side. Tk uses compass directions. |
| `justify="left"` | Align separate text lines with each other on the left. |
| Label `width=28`, `height=3` | Reserve space measured in text characters and lines. |
| Canvas `width=12 * self.CELL` | Reserve 432 drawing units for 12 columns. |
| `wraplength=560` | Wrap a long feedback message after about 560 units. |
| `highlightthickness=1` | Give the canvas a thin border. |
| `.configure(state="disabled")` | Prevent a button from being pressed. |
| `.configure(image=..., text="")` | Show the robot portrait without label text. |

Some lines list named arguments to a call that starts on an earlier line.
Python allows those line breaks inside parentheses. The closing `)` finishes
the call. Adjacent quoted strings inside a call join into one string, as in
the legend. The help message builds its text with `+=`, adding one part at a time.

## Tkinter defaults and images

`self.root.option_add("*Label.foreground", "#203047")` sets the default text
color for labels created afterward. The `*` is part of Tkinter's option-pattern
string. It is not Python multiplication. The other option patterns set button
backgrounds, disabled text, and borders so Mac dark mode remains readable.

`PhotoImage` loads a PNG. `master=self.root` associates it with this Tk window.
The small and large image dictionaries keep references to those image objects.
Without those references, a loaded image can disappear after the method returns.
`except tk.TclError` handles an image-load failure. `pass` deliberately does
nothing there because `draw_robot()` has a plain robot-face fallback.

The filename f-string `f"robot_{mood}.png"` creates names such as
`robot_ready.png`. The second filename adds `_large` for the side portrait.

## Clicks, buttons, and closing

`canvas.bind("<Button-1>", self.on_click)` connects a left click to that method.
Tkinter supplies an `event` with coordinates relative to the canvas.
`event.y // self.CELL` finds the row and `event.x // self.CELL` finds the column.
`//` is whole-number division: `80 // 36` is 2.

`command=self.on_run` passes a method to call later. The lack of parentheses
matters. `command=self.on_run()` would call it while building the button.
`root.protocol("WM_DELETE_WINDOW", self.close)` uses the same idea for the
window's close button. `resizable(True, True)` allows resizing both axes.
The full-screen button and F11 toggle `root.attributes("-fullscreen", ...)`;
Esc sets it to `False`.

## Drawing coordinates

`x = col * self.CELL` and `y = row * self.CELL` find a cell's upper-left corner.
`create_rectangle(x, y, x + self.CELL, y + self.CELL, ...)` draws that square.
`fill` is its inside color and `outline` is its border color.

`create_line` draws the gift ribbons. Its small offsets keep them inside a cell.
`x + 18, y + 18` is the center because each cell is 36 units wide.
`create_text` places S/E there; `create_image` centers the bot there.
`create_oval` draws the fallback robot's two eyes. A drawing `width=3` means
line thickness, unlike the character-based width on a text label.

`canvas.delete("all")` clears the previous picture before rebuilding it.
`draw` loops through every row and column and calls `draw_cell` for each
square. After drawing the squares, it calls `draw_robot` once. This keeps
the bot above the board and keeps each drawing method short.
`if text:` is true when the label string contains S or E and false for `""`.
`if self.mood in self.robot_images` checks that the required PNG actually loaded.

## Animation and scoring

`self.running` records whether the bot is moving. The input handlers check it
before letting the player edit. `self.route[self.step_index]` is the current
bot cell. After drawing it, the method either finishes or advances the index.

`delays` maps speed names to milliseconds. `self.speed.get()` reads the menu
choice and `delays[...]` looks up its delay.

`self.root.after(delay, self.animate_step)` schedules another short callback.
Its returned ID is stored in `animation_id`. Tkinter remains free to process
Reset and closing between callbacks. `after_cancel(animation_id)` stops a
pending step. The callback clears the old ID when it begins, since that
particular scheduled step is no longer waiting.

`score = steps - self.board.original_steps` calculates the detour. Reaching
the target changes the face to `"win"`. A completed score replaces the stored
best only when it is higher. `show_score` displays the same calculation while
editing, but does not save it or unlock levels.

## Tests and their extra library calls

The test files use Python's `unittest` library. Each `test_...` method checks
one behavior. `assertEqual` compares values; `assertTrue`/`assertFalse` check
yes/no results; `assertIsNone` checks for no result; `assertIn`/`assertNotIn`
check membership. `with self.assertRaises(ValueError)` expects a rejected move.
`subTest` identifies the particular cell or level if a repeated check fails.
Inheriting from `unittest.TestCase` gives each test class these assertions and
lets the test runner discover its methods. `assertIs` checks object identity;
the greater/less assertion methods compare numbers.

`setUp` runs before each window test. `tearDown` closes the window and removes
temporary files afterward. `TemporaryDirectory` keeps tests away from real
scores. `withdraw` hides a test window; `deiconify` shows it when mouse binding
needs a visible canvas. `event_generate` produces a test click and `invoke`
presses a button through Tkinter.

`SimpleNamespace` makes a small object with `x` and `y`, like a click event.
`root.update()` processes pending Tk events during a test. `time.monotonic()`
measures the test timeout. The short `sleep` is used only in tests, not in the
game animation. `patch` temporarily makes `PhotoImage` raise an error so the
missing-art fallback can be checked without deleting any files.
`Path.write_text(...)` creates a test score file, and `Path.exists()` checks
whether it was created. `root.tk.call('after', 'info', scheduled)` asks Tk
about a timer ID directly. The cancellation test expects `TclError` because
that ID should no longer refer to a pending timer.

## Starting and stopping

`root = tk.Tk()` creates the window. `GameWindow(root)` creates this game's
controls and board. `root.mainloop()` waits for user events. `root.destroy()`
closes it. The `if __name__ == "__main__"` check starts the game when this
file is run directly, but not when another file imports its functions for tests.

[Back to the project](../README.md)
