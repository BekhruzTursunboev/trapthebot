# Make this code something you can explain

These are exercises, not claims about work you have already done. Do them
yourself, keep the changes you like, and update the AI disclosure accurately.
Changing a color alone does not establish ownership of the algorithm.

## 1. Make and explain a rule change

Open `levels.py`. Choose a new level 1 target or gift budget. Before changing
it, predict what the game will do. Check that the target is reachable with your
budget by playing. Explain why you kept or rejected that setting.

The current target is 4 and a single gift at `(8, 6)` reaches it. A known
five-gift layout reaches 22 extra steps, but that is not a proven maximum.

## 2. Change one part of the algorithm yourself

Read `shortest_path`. Find the four neighbors of a cell. Change their order,
then run the unchanged board. Predict whether the shortest distance changes.
Explain why the displayed route may change while the minimum step count stays
the same. Run the model tests afterward.

```sh
python3 -m unittest -v test_trap_the_bot
```

## 3. Add your own defensive test

Write a small test for an edge case you can explain. For example, create an
open board with a budget of one gift. Place a gift, reject a second gift, then
verify that both the wall set and undo history still describe only the first
successful move. Explain why rejected moves must not enter the history.

If you ask AI to write the test, disclose that help. Do not claim the test as
independently written.

## Explain these without reading the guide

For meaningful coding ownership, choose a core method such as `toggle_wall`
and write your own implementation from its requirements, rather than copying
the supplied code. Check bounds, protected cells, the gift budget, and exit
reachability. Record only successful changes. Test it and explain a mistake
you actually fixed. The small exercises above are preparation, not a guarantee
that the course's student-contribution requirement has been met.

- Why does BFS return a shortest route here?
- What does the parent dictionary store?
- Why does a route with 23 cells represent 22 steps?
- How do pixel coordinates turn into a row and column?
- How does the program test a wall without changing the real board first?
- Why does animation use `after()` rather than a long loop with `sleep()`?
- What happens when Reset cancels a scheduled step?
- What can the Hint button miss?
- What is previewed, what is saved, and when does a level unlock?

## Where these ideas appear in class

| Class topic | Game example |
| --- | --- |
| Conditions and loops | Check neighbors and reject illegal cells. |
| Lists | BFS waiting queue, path list, undo history. |
| Sets and dictionaries | Walls, visited parents, level settings, visited boards. |
| File I/O | Load and save best scores. |
| Classes and objects | `MazeBoard` stores rules; `GameWindow` manages the interface. |
| Exceptions | Raise `ValueError` for an illegal move and catch it in the click handler. |
| GUI and MVC | Model rules stay separate from drawing and input handlers. |
| Animation and images | `after()` callbacks and stored `PhotoImage` objects. |
| Efficiency | Each cell enters the BFS queue once. Hints repeat BFS for candidate gifts. |

Keep a short note of the change, your prediction, what happened, and why.
Use your actual observations when answering questions at the fair.
