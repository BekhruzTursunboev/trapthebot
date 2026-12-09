# Trap the Bot: questions a TA might ask

Start with the first ten questions. Answer out loud before reading the answer.
For each answer, explain the reason and give a small example. Knowing the name
of a function is useful, but explaining its behavior matters more.

These answers describe the current program. They are study notes, not claims
about which parts you personally wrote. Use your own words.

## New visual practice

Use `booth/06_BFS_Worked_Example.pdf` to explain the waiting line aloud.
Then use `booth/09_Parent_Links_and_Route.pdf` to trace the parents back from H.
Both pages show the complete results beside the real code. The same small
grid appears in main slides 6–8.

For a mock TA interview, explain an answer out loud and open the matching
extra slide: 11 for BFS correctness, 12 for parents, 13 for Hint, 14 for class
responsibilities, 15 for animation, and 16 for tests and complexity.
Slides 17–19 cover click coordinates, the click handler, and level unlocking.
The public print pack uses completed examples. The practice questions below
are for your own rehearsal.

For the route-choice question, use `booth/10_Why_the_Shorter_Route_Wins.pdf`.
It shows an example where A is checked first but a route through B takes four
moves instead of six. After S, the waiting line is A, B. Checking A adds C at
the back, leaving B, C. B therefore gets checked before A's new cell C.

## The ten answers to know first

### 1. What is the computational part of this game?

The player changes the maze by placing gift walls. The program finds a shortest
escape route through that changed maze, checks that the exit is reachable, and
calculates how many extra moves the gifts created. Hint repeats the search for
possible added gifts and compares their effects.

Follow-up: **Are you maximizing or minimizing the route?**
The player tries to maximize the length of the shortest available route. BFS
finds that shortest route for one fixed layout. BFS does not choose the best
arrangement of gifts. The player chooses the layout.

Where: `shortest_path`, `MazeBoard.toggle_wall`, `MazeBoard.find_hint`.

### 2. Why does BFS find a shortest route?

It checks cells in order of their distance from the start: first zero moves,
then one move, then two, and so on. Newly discovered cells join the back of a
waiting line. Every legal move costs one step, so the first time it reaches the
exit in this order gives a minimum number of moves.

Follow-up: **Would that still work if some moves cost five?**
Ordinary BFS minimizes the number of edges, or moves. With different costs,
that can differ from the cheapest route. Dijkstra's algorithm would be a
suitable next approach for nonnegative movement costs.

Do not say BFS tries every complete route. It explores cells and neighbor links.

Where: `shortest_path`, especially the waiting list and neighbor loop.

### 3. How did you implement the waiting line?

`waiting` is a list. `index` points at the next cell to check. Reading
`waiting[index]` gets that cell, and `index += 1` advances the pointer. Newly
found cells join the end with `waiting.append(cell)`.

The list still contains already checked entries. The entries from `index`
onward are the ones waiting to be processed.

Follow-up: **Why not remove the first element each time?**
Removing index zero from a Python list shifts the remaining elements. Moving
an index forward avoids that repeated shifting. A `deque` would be another
valid queue implementation, but this program uses a list and index.

Where: `shortest_path`, lines 22–28 and 44.

### 4. What does `previous` store?

It maps each discovered cell to the cell that led there. For example,
`previous[(1, 1)] = (0, 1)` means the search reached `(1, 1)` from `(0, 1)`.
The start maps to `None` because it has no parent.

It has two jobs: remembering parent links and checking whether the search has
already discovered a cell. The search records a cell as soon as it adds it to
the waiting line, so two neighbors cannot add the same cell again.

Follow-up: **How do those links become a route?**
Start at the exit. Append it to a list, follow its parent, and repeat until
reaching `None`. This gives exit-to-start order. Reverse the list to get
start-to-exit order.

Where: `previous = {start: None}`, `previous[cell] = current`, and reconstruction.

### 5. What happens when a player clicks?

Tkinter calls `on_click` with an event containing pixel coordinates. The handler
converts them to a grid cell, then asks `MazeBoard.toggle_wall` to make the edit.
For an eligible new gift, the board checks a temporary copy of the walls with
BFS. If the exit is unreachable, it raises `ValueError`. The handler catches
that error and displays the message. Otherwise, it refreshes the preview and
screen.

Follow-up: **Why a temporary copy?**
A rejected trial must leave the real board unchanged. Only a successful new
gift enters `player_walls` and the undo history.

Where: `on_click`, `toggle_wall`, `all_walls`.

### 6. How is the score calculated?

Moves equal `len(route) - 1`. Score equals current moves minus the original
moves for that level. A route containing 27 cells has 26 moves. On level 1,
the original route has 22 moves, so 26 moves earns four points.

Follow-up: **Is the original route always 22 moves?**
No. The original move counts are 22, 22, and 24 for levels 1, 2, and 3. Each
board calculates its own baseline when it is created. The score uses that
stored baseline, not a hard-coded 22.

Where: `MazeBoard.__init__`, `show_score`, `finish_run`.

### 7. Why are there two classes?

`MazeBoard` stores the board state and implements the game rules. `GameWindow`
builds the interface, handles input, and animates the robot. The window asks
the board to perform an action, then displays the result.

Follow-up: **What practical advantage does that give you?**
The board rules can be tested without opening a Tkinter window. Interface
details do not need to be part of the route-search algorithm.

Follow-up: **What is `self`?**
It is the particular object whose method is running. `self.player_walls`
belongs to one board. A different board object can have different gift walls.

Where: `class MazeBoard`, `class GameWindow`.

### 8. How does the animation work without freezing the window?

`animate_step` draws one position, advances the route index, and uses
`root.after(delay, self.animate_step)` to request a later step. It returns
control to Tkinter between steps so the window can handle other events.

Follow-up: **Why not use a loop with `sleep`?**
Sleeping inside the main interface callback would stop that callback from
returning. Tkinter would have trouble processing clicks and redraws until it
finished. The game uses timer callbacks instead of a blocking animation loop.

Follow-up: **What does Reset do with a scheduled step?**
`stop_animation` cancels the saved callback ID with `after_cancel` and clears
the running flag. Reset then clears gifts and the preview. Saved best scores
remain.

Where: `animate_step`, `stop_animation`, `on_reset`.

### 9. How does Hint work? Is it optimal?

It tries one gift in each eligible empty cell on a temporary board, runs BFS,
skips trials with no escape, and compares the route length with the current
one. It returns the cell with the largest positive immediate gain.

It finds the best immediate single addition under those rules. It does not
search combinations, suggest removing a gift, or find the best complete maze.

Follow-up: **What happens if two gifts would give the same gain?**
The loops check rows and then columns. The code replaces the best result only
when `gain > best_gain`, so it keeps the first tied candidate it found.

Follow-up: **Can Hint return nothing even with gifts left?**
Yes. No single legal addition may lengthen the route. Rearranging several
gifts could still help.

Where: `MazeBoard.find_hint`.

### 10. How do you know the program works?

There are 33 tests. Model tests check simple route lengths, neighboring steps,
unreachable exits, illegal gifts, undo, hint behavior, score files, and legal
passing layouts. Window tests use real Tkinter widgets and timers to check
clicks, animation, reset, level changes, and score previews.

Follow-up: **Give one specific test and why it matters.**
A 3 by 3 board starts at `(0, 0)` with a fixed wall at `(0, 1)`. A proposed
gift at `(1, 0)` would trap the start. The test expects `ValueError`, checks
that no gift was kept, and verifies a route still exists on the original board.
Another test checks that this rejected edit does not enter the undo history.

Follow-up: **Do passing tests prove the whole game is correct?**
No. They cover selected cases. The reason BFS finds a shortest route comes
from its search order and equal movement costs. Tests help check that the
implementation follows those rules.

Where: `test_trap_the_bot.py`, `test_game_window.py`.

## Follow-ups that check deeper understanding

### Can adding a wall make the shortest route shorter?

No. Adding a wall only removes available routes. Among the routes that remain,
the shortest length can stay the same or increase. If no route remains, the
program rejects the placement. A legal gift can therefore score zero.
Removing a player wall may reduce the current score, but the remaining player
walls still cannot produce a route shorter than the original fixed maze.

### Why does removing a gift skip the route check?

Removing a wall opens possibilities. It cannot destroy the escape route that
already exists. The budget check is also inside the addition branch, so a
player can remove a gift even when all gifts are in use.

### What stops BFS from going around in circles?

`cell not in previous`. Once the search discovers a cell, it does not add that
cell again. On a finite grid there are only finitely many cells to process.
If the queue is exhausted without reaching the exit, it returns `None`.

Without the discovered-cell check, the same cells could keep joining the queue.
An unreachable exit could cause endless repeated exploration. Replacing parent
links repeatedly could also break the route reconstruction, including losing
the start's `None` parent.

### Why check up, right, down, left?

Those are the four legal moves. Their order breaks ties between equally short
routes. Changing the order can change the drawn route while preserving its
minimum move count. It does not make the search choose a longer route.

### What if the start and exit are the same?

The standalone `shortest_path` function returns a list containing that one
cell if it is in bounds and unblocked. That route needs zero moves. The game's
normal boards have different start and exit cells because their size is at
least two.

### Can a score be odd, such as three extra moves?

Under the current rules, no. Imagine coloring the grid like a checkerboard.
Each horizontal or vertical move changes color. Every route between the same
start and exit therefore has the same even-or-odd move count. Subtracting two
such counts gives an even number. A three-point target could still be reached
with a score of four because the program checks `score >= target`.

### How does a pixel become a cell?

`row = event.y // 36`, `col = event.x // 36`. Rows follow vertical position and
columns follow horizontal position. For a click at x = 54 and y = 90, the cell
is `(2, 1)` in Python. That is the third row and second column when counting
from one. `//` gives the integer quotient for these nonnegative coordinates.

### What is the difference between `self.on_click` and `self.on_click()`?

Without parentheses, the program passes the method to Tkinter so Tkinter can
call it later. Parentheses would call it immediately while building the
window. A mouse callback receives an event. A button command such as
`command=self.on_run` is called without that mouse-event argument.

### Why sets for walls, a list for undo, and a dictionary for parents?

A set stores unique wall coordinates and supports fast average membership
checks. Undo needs order, so it uses a list as a stack: append a successful
edit and pop the most recent one. Parents need a cell-to-parent relationship,
so they use a dictionary. Coordinates are tuples such as `(8, 6)`, which can be
set members and dictionary keys.

### Why can Undo store just the cell rather than the whole board?

Each successful edit toggles one cell. Undo works backward through those
edits. If the cell currently contains a gift, remove it. Otherwise, put its
gift back. Last-in, first-out order restores the previous valid state.

An invalid edit never reaches `changes.append(cell)`, so it has nothing to undo.
Reset clears both gifts and history. There is no Redo feature.

### What does the program save? When does it unlock a level?

Finishing a run updates the best score if the new score is higher. The file
contains one integer per level. `-1` means unplayed, which is different from
playing and scoring zero. A level unlocks when all earlier best scores meet
their targets. A score preview alone does not unlock anything.

Gift layouts and undo history stay in memory while switching levels. They
are not saved across launches. Best scores persist in `scores.txt`.

### What if the score file is missing or damaged?

A missing file is normal on the first run, so the loader returns three `-1`
values without a warning. Bad contents or a read error cause fresh scores and
a warning. A failed save keeps the result in memory and shows a message, but
that result may be lost after closing the program.

The file is a simple local convenience. Editing valid numbers in it can change
progress. The program does not prevent players from editing their own saves.

### Is the robot machine learning or an online AI service?

No. At runtime it uses a programmed BFS algorithm. It does not train a model,
learn from previous players, or call an AI API. The robot pictures are PNG
assets that were generated beforehand and then loaded by Tkinter.

### How do the pictures and interface work?

Tkinter Canvas draws the grid, gift ribbons, route colors, and robot image.
`PhotoImage` loads the PNG files. The window keeps references in dictionaries
so Tkinter can continue displaying them. If the PNGs cannot be loaded, the
program draws a basic blue robot face instead.

### Could it handle a much larger grid?

The model accepts sizes from 2 to 30, but the current window is designed for
the supplied 12 by 12 maps. Changing only the model size would not fully adapt
the interface. Hint also gets much more expensive on larger grids.

### How efficient is the route search? And Hint?

Let V be the number of grid cells and E the neighbor links. BFS processes a
cell once and checks its neighbors, so its time is O(V + E), with O(V) extra
memory. This uses average constant-time set and dictionary membership. The
list-and-index queue avoids repeatedly shifting a Python list.

Each cell has at most four neighbors, so on this grid E is proportional to V.
A BFS is therefore O(V). For an n by n grid, V = n squared, giving O(n squared).

Hint may run a search for each of O(V) candidate cells. Its worst-case time
is O(V squared), or O(n to the fourth) for an n by n grid. It checks candidates
one at a time, so its extra memory stays O(V). Copying a wall set for a trial
also costs up to O(V), which fits this same time bound.

In plain words: one route search grows roughly with the number of squares.
Hint repeats that search many times. These bounds describe the search and
hint, not every part of drawing the interface.

### Does using `after` mean the whole program can never freeze?

No. It lets the walking animation return control between steps. Hint still
runs synchronously, so a much larger search could pause the interface. The
current boards are small. A possible improvement is to split hint trials into
small scheduled batches while keeping all widget updates on the Tkinter thread.

### What are some real limitations?

Hint considers one added gift, layouts are not saved across launches, the UI
assumes 12 by 12 maps, and the test layouts prove reachable targets rather than
maximum scores. A useful next step is observing classmates play and using their
feedback to adjust the difficulty. Do not claim that user testing has already
happened unless you have actually done it.

## Predict these before checking the answers

### A. Trace a tiny BFS

Use an open 3 by 3 grid, start `(0, 0)`, exit `(2, 2)`, and the current neighbor
order: up, right, down, left.

1. What are `waiting` and `index` after processing the start?
2. Which cell is processed next?
3. After processing that next cell, what is `waiting`?
4. Why will `(1, 1)` not join twice?
5. Which route is returned, and how many moves does it need?

### B. Predict a rejected edit and Undo

```python
board = MazeBoard(3, set(), wall_limit=1)
board.toggle_wall((1, 1))
```

1. Does the center gift change the shortest distance from `(0, 0)` to `(2, 2)`?
2. What happens if you now try `board.toggle_wall((1, 2))`?
3. What should `player_walls` and `changes` contain after that rejected trial?
4. Remove the center gift by toggling it again. What does Undo then do?

### C. Predict these rule changes

1. Change only animation speed. Does the score change?
2. Change the level 1 target from 4 to 5. Does the one-gift, four-point layout pass?
3. Change BFS neighbor order. Must the route drawing remain identical?
4. Add diagonal moves costing one. Does BFS still minimize move count?
5. Add diagonal moves costing 1.4 while straight moves cost one. Does ordinary
   BFS now guarantee the minimum total movement cost?

### D. Trace preview versus a finished run

On a fresh level 1, add a gift at Python `(8, 6)`. The preview shows four extra
moves. Before pressing Run Bot, is the next level unlocked? Is there a new save?
What happens after the animation finishes? What happens to that best score if
you reset the board afterward?

## Answer key

A1. `waiting = [(0, 0), (0, 1), (1, 0)]`, `index = 1`.
A2. `(0, 1)`.
A3. `[(0, 0), (0, 1), (1, 0), (0, 2), (1, 1)]`, with `index = 2`.
A4. The first discovery adds it to `previous`; later checks skip it.
A5. `[(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]`: five cells, four moves.

B1. No. The route can go around the center in four moves.
B2. It raises `ValueError` because the one-gift budget is already used.
B3. `player_walls = {(1, 1)}`, `changes = [(1, 1)]`. Nothing new was recorded.
B4. Undo puts the center gift back because the latest successful action removed it.

C1. No. Speed only changes the time between positions.
C2. No. Four is less than five. Under these rules a score meeting five would be
at least six because scores are even.
C3. No. A tied route can look different while having the same minimum length.
C4. Yes, if every legal move still costs one. The route and parity rules change.
C5. No. Fewest moves need not mean lowest cost when move costs differ.

D. Preview alone does not unlock or save. Finishing the run records the score
of four, saves the best score if writing succeeds, and unlocks level 2. Reset
clears gifts but keeps that saved best score.

## A short mock interview

Ask a friend to pick five of these without showing you the answers:

1. Explain the game and its computational contribution in 30 seconds.
2. Why does BFS give a shortest route here?
3. What would break if you removed the discovered-cell check?
4. Explain why the temporary wall copy matters.
5. What does `previous` contain after the first step of a tiny search?
6. Why can a legal gift score zero?
7. Does Hint find the globally best arrangement?
8. How are preview, animation, and saving different?
9. Name a specific test and explain what mistake it would catch.
10. Explain a limitation and a reasonable next step.

A strong answer is short, gives a reason, and survives a follow-up. If you
cannot trace a three-by-three example yet, return to the first ten questions
and practise those examples before trying to memorize more terminology.

## If they ask about your own work or AI help

Describe the help accurately: algorithm brainstorming, Tkinter research,
assistance with code and debugging, tests and documentation, and generated
artwork. Then describe the decisions or code changes you actually made. The
recorded design requests include the interactive game direction, simple Python
syntax, and holiday theme. Do not present an AI-written function as independently
written by you.

If they ask about a bug you fixed, use one you really worked on. You can explain
how timer cancellation works without claiming you personally discovered the bug.

If you get stuck on a technical question, say: “Let me trace a small example.”
Work through the waiting line, parent links, or wall set on paper. If you still
are not sure, say which part you know and which part you would need to check.

## Small changes you can practise yourself

Work in a copy of the project so the demo version stays intact. Predict the
result before making a change.

- Change BFS neighbor order. Compare minimum move counts and route shapes.
- Change one level target or gift budget. Explain when the level should unlock.
- Add a test for a behavior you understand, such as a rejected second gift
  leaving both walls and undo history unchanged.
- Implement a core method from its rules yourself, then compare its behavior.
  Record a mistake you actually made and how you found it.

For the model tests, run from the project folder:

```sh
python3 -m unittest -v test_trap_the_bot
```

These exercises are preparation until you personally complete them. Update the
project credits accurately if you use more help.
