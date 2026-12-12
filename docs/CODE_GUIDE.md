# Trap the Bot: code guide

Read [levels.py](../levels.py), then the functions, `MazeBoard`, and
`GameWindow` in [trap_the_bot.py](../trap_the_bot.py).
For Python syntax and Tkinter options, see
[Reading the Python line by line](READING_THE_CODE.md).

## Main logic in human language

```text
Open window → load best scores → create level → draw board
                                      ↓
                                Wait for input
                    ┌─────────────────┼───────────────────┐
                 Click cell         Run Bot             Hint
                    ↓                 ↓                   ↓
            Check the rules    Find shortest route   Try each empty cell
                    ↓                 ↓                   ↓
            Would exit stay    Move one cell using   Keep the wall with
               reachable?       a short timer       the biggest detour
               /       \              ↓                   ↓
             No        Yes     Reached the exit?     Highlight suggestion
             ↓          ↓        /          \
         Show error   Add or    No           Yes
                      remove    ↓             ↓
                       wall   Schedule     Score extra steps
                        ↓     next move       ↓
                     Redraw               Target reached?
                                           /        \
                                         No         Yes
                                         ↓           ↓
                                      Try again   Unlock next level
                                              \   /
                                          Save improved best
```

## Values used throughout

`(row, col)` is one cell, starting at `(0, 0)` in the top-left corner.
Rows increase downward; columns increase to the right. A tuple is convenient
because it can be a set member or dictionary key.

`fixed_walls` and `player_walls` are sets. This prevents duplicate walls and
makes checking whether a cell is occupied simple. `changes` is a list recording
successful edits in order. `LEVELS` is a list of three dictionaries.

## The free functions

### `inside_board(size, cell)`

Read the cell's row and column and check that each is between zero and
`size - 1`. Pathfinding, board setup, and gift placement call the same helper,
so the boundary rule is written in one place.

### `shortest_path(size, start, goal, walls)`

1. Reject endpoints outside the grid or inside walls.
2. Put the start in `waiting`. Set `previous[start]` to `None`.
3. Read the next waiting cell using `index`, then advance `index`.
4. Check its up, right, down, and left neighbors.
5. For each legal, unvisited neighbor, remember its parent and append it.
6. At the goal, follow parents backward, then reverse that list.
7. Return `None` if the waiting list runs out before reaching the goal.

`previous` has two jobs: it tells us whether a cell was visited and stores the
parent needed to rebuild the route. The waiting list is a queue: cells added
earlier are read earlier. We advance an index rather than remove from the
front, which avoids repeatedly shifting the list.

Why shortest? All one-step cells enter the queue before two-step cells, then
three-step cells, and so on. Every move has the same cost. The first time BFS
reaches the exit therefore gives a shortest route. There may be several tied
routes; the neighbor order decides which one is shown.

For an N by N grid, BFS uses O(N²) time and space: each cell is added once and
has at most four neighbors. The hint repeats BFS for up to N² placements, so
its worst-case time is O(N⁴). The fixed 12 by 12 boards keep that manageable.

### `make_board(level_number)`

Check that the level exists. Loop through the text map. Add each `#` position
to the fixed-wall set. Reject nonsquare maps or unknown symbols. Return a
`MazeBoard` with that level's map and wall limit.

### `level_unlocked(level_number, best_scores)`

Reject a nonexistent level. Check every earlier level's best score against its
target. Return `True` only when all earlier targets have been reached.
Level 1 has no earlier levels, so it is always available.

### `load_scores(filename)` and `save_scores(filename, scores)`

Store one integer per line, in level order. `-1` means not played. Loading checks
the number of lines and values. Missing files are normal; invalid or unreadable
files return fresh scores and a warning. Saving returns `False` for a file error
so the interface can explain the problem without ending the game.

## `MazeBoard`: data and rules

| Method | Responsibility |
| --- | --- |
| `__init__` | Validate settings, copy fixed walls, create empty player walls and history, calculate original shortest steps. |
| `all_walls` | Return a combined copy of fixed and player walls. |
| `find_route` | Run BFS using the current walls. |
| `toggle_wall` | Check bounds and protected cells. Remove an existing gift, or check budget and reachability before adding one. Record successful changes. |
| `undo` | Pop the most recent edit and toggle that cell back. Return whether there was an edit to undo. |
| `reset` | Clear the player's walls and edit history. |
| `find_hint` | Try each legal added wall on a copy. Keep the cell with the largest positive increase in steps. Leave the real board unchanged. |

A temporary `candidate` wall set lets us test a move before committing it.
`raise ValueError(...)` rejects a bad move. The window catches the exception
and displays its message. Invalid moves never enter the undo history.

Undo works because adding and removing the same wall are opposite operations.
Reversing edits in last-in, first-out order restores a previously legal board.

## `GameWindow`: drawing and events

`self` means this particular game object. Its attributes keep values available
between separate clicks and timer callbacks. `StringVar` holds text that updates
the corresponding label when `.set(...)` is called.

| Method | Responsibility |
| --- | --- |
| `__init__` | Set initial state, load scores and artwork, build widgets, open level 1, register the close handler. |
| `load_images` | Load small board icons and large portraits; keep references on `self`. Use drawn faces when files are missing. |
| `build_window` | Set window colors, create the canvas and mouse binding, and call the layout methods. |
| `build_header` | Create the title, short introduction, and level heading. |
| `build_controls` | Create the side panel with portrait, scores, buttons, speed menu, legend, and help. |
| `build_buttons` | Create and place Run, Reset, Undo, and Hint. |
| `build_footer` | Create level navigation, full-screen and music buttons, feedback, and Santa artwork. |
| `toggle_fullscreen`, `leave_fullscreen` | Toggle full screen or return to the normal window. |
| `load_level` | Check unlock status, cancel an old run, create a board on its first visit or reuse it later, clear the route preview, update the display. |
| `clear_preview` | Clear the displayed route and hint, put the bot at the start, restore the ready face, and show the score preview. |
| `show_score` | Find the current shortest route and show original, current, and extra steps. This does not record a best score. |
| `draw` | Clear the canvas, loop through cells, draw the bot, and update the portrait and wall count. |
| `draw_cell` | Draw one square with its color, gift ribbons, S/E label, and hint outline. |
| `draw_robot` | Draw the current bot image, or the plain face when artwork is unavailable. |
| `update_controls` | Enable or disable buttons according to running state, undo history, and level unlocks; display the best score. |
| `on_click` | Turn pixel coordinates into a cell, ask the board to edit it, catch invalid moves, and redraw. |
| `on_run` | Find the route, mark the bot as running, disable editing controls, and start animation. |
| `animate_step` | Draw the bot at the next route cell. Finish at the exit; otherwise schedule the next step. |
| `finish_run` | Calculate extra steps, choose the feedback and face, update an improved best, save it, and refresh buttons. |
| `stop_animation` | Cancel the scheduled callback, if any, and clear the running flag. |
| `on_reset` | Stop animation, reset the board, clear the preview, and redraw. |
| `on_undo` | Ignore requests during a run; otherwise reverse the last edit and redraw. |
| `on_hint` | Ignore requests during a run; otherwise ask the board for a hint and explain the result. |
| `previous_level`, `next_level` | Ask `load_level` for the neighboring level. |
| `show_help` | Display the rules in a small message box. |
| `close` | Cancel animation, stop music, and destroy the window. |

### Turning a click into a cell

```python
cell = (event.y // self.CELL, event.x // self.CELL)
```

Each cell is 36 pixels wide and high in Tkinter's coordinate system. Integer
division removes the remainder: x = 80 belongs to column `80 // 36`, which is 2.
`event.y` gives the row and `event.x` gives the column, relative to the canvas.
Drawing reverses this: x = column × 36 and y = row × 36.

### How the animation stays interactive

```python
self.root.after(delay, self.animate_step)
```

This asks Tkinter to call the method after a short delay. It does not pause
Python in a long loop, so the window can still handle Reset and closing.
The returned timer ID is saved in `animation_id`. `after_cancel` uses that
ID to prevent an old run from continuing after a reset or level change.

When passing `command=self.on_run`, the missing parentheses matter: we pass
the method to Tkinter to call later. Writing `self.on_run()` would run it
immediately while constructing the button.

### Counting steps and points

A route containing three cells has two moves, so steps are `len(route) - 1`.
If the original board needs 22 moves and your gifts make it need 30, the score
is `30 - 22 = 8` extra steps. A score counts when the animation finishes.
Only a score better than the stored best replaces that best.

The preview updates before animation so players can see whether a gift helped.
It does not save a best score or unlock a level. `finish_run` does those jobs
when the bot reaches the exit.

`self.boards` maps each visited level number to its `MazeBoard` object.
Later visits reuse the object, including its gifts and undo history. Closing
the program discards those layouts. Only the best score list is saved to disk.

### Starting the program

`main()` creates the Tk root window, creates a `GameWindow`, starts optional
music, and calls `root.mainloop()`, which waits for events. The final `if __name__ == "__main__"`
check starts the game when the file is run directly. Importing it in tests
does not launch a game automatically.

## A short showcase

1. Explain that the player designs the detour and the bot uses BFS.
2. Run the unchanged board, then add gifts and run again to compare steps.
3. Click the start or a gray wall to demonstrate rule checking.
4. Show Undo and Hint, then reach the target and open the next level.
5. Explain one method you understand, such as `toggle_wall` or `shortest_path`.

If you need a reliable demonstration layout, the level 1 wall cells below
produce 22 extra steps. Coordinates are zero-based `(row, column)`:
`(1, 5), (2, 6), (4, 2), (8, 6), (9, 4)`. They are a passing example, not a
claim that this is the best possible score.

## Christmas graphics and full screen

`load_images` keeps the red texture, standing Santa, button background, and
robot faces in dictionaries so Tkinter can keep showing them. A missing
decoration is skipped, and the robot still has a drawn fallback.

The header, controls, and footer sit inside `self.content`. Packing this
frame with `expand=True` centers the game when the window grows. The board
still uses the same 36-pixel cells and mouse coordinates.

`toggle_fullscreen` reads the window's full-screen setting and changes it
to the opposite value. The button and F11 call that method. Esc calls
`leave_fullscreen`, which sets the value to False. These methods only change
the window. They do not change walls, routes, scores, or saved progress.

## Optional music

`music.py` keeps audio outside the board rules. It starts the Mac audio player
as a separate process and uses a Tkinter timer to check when the track ends.
The Music button stops that process and cancels the timer. If the player
fails, the music turns off and the game stays playable.

[Back to the project](../README.md)
