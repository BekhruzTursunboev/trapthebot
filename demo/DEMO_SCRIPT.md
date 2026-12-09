# Trap the Bot: what to say

Use slides 1-10 for a roughly six-minute presentation, including a short turn
in the game. Slides 11-19 are extra explanations for questions. The PowerPoint
also has speaking notes. Practise the ideas in
your own words instead of memorizing every sentence.

Before starting, open the slides and game. Use level 1, no gifts, and Normal
speed. Keep the game ready to switch to. This talk does not require opening
the source code.

For the table, use `booth/PRINT_THIS_Demo_Table_Pack.pdf`. Copy counts and
setup instructions are in `booth/PRINT_GUIDE.txt`. Use a separate 90-second,
no-Hint round for the paper leaderboard; Hint is fine when teaching the game.

## Slide 1: introduce the game — 0:00–0:20

“This is Trap the Bot. You place gifts to make Santa Bot take longer to reach
the exit. He always follows a shortest route. The challenge is to create a
detour while keeping a way out.

“I wanted a game classmates could learn quickly and actually try. I chose
the holiday theme because the showcase is close to Christmas and New Year.”

Point to the robot. Explain another personal reason only if it is true for you.

## Slide 2: explain the rules — 0:20–0:45

“S is the start and E is the exit. Gray walls are fixed. Orange gifts are the
walls you place. You get five gifts on this level.

“The score is the extra moves compared with the original board. If the bot
originally needs 22 moves and your changes make it need 26, you get four
points. That is the first level's target.”

Make the goal clear before discussing the algorithm. Extra moves mean a
longer shortest route, and a completely blocked exit is an illegal placement.

## Slide 3: give someone a turn — 0:45–1:30

“Where would you put one gift to add four extra moves? Pick a white square
and let's try it.”

Switch to the game. Give the person about 20 seconds. Let them read the score
preview. Use Undo or Hint if needed, then Run Bot.

Your reliable example is row 9, column 7 when counting from one. In Python it
is `(8, 6)`. The preview changes to 26 moves. Run Bot records the result and
unlocks level 2. Return to the slides after the bot finishes.

## Slide 4: explain what changed — 1:30–1:50

“This gift closes a useful crossing. Another way out still exists, but the
shortest route now needs 26 moves. Subtract the original 22, and the score is
four.

“The bot still follows a shortest route. We changed the maze around him.”

Point to the orange gift, then follow the blue detour with your cursor.

## Slide 5: explain the main workflow — 1:50–2:30

“The program turns a click into a row and column. It checks whether that cell
can be changed and whether any gifts are left.

“Before adding a new gift, it tries that gift on a copy of the walls. Then it
runs the route search. If the exit becomes unreachable, it rejects the gift
and keeps the real board unchanged. If a route exists, it keeps the gift and
updates the score preview.

“Run Bot starts the animation. Finishing a run saves a new best score and
checks whether the next level should unlock.”

Follow the arrows. Explain the rejected branch as well as the accepted one.
Removing a gift takes a simpler branch because removing a wall cannot block
an existing route.

## Slide 6: explain BFS — 2:30–3:10

“BFS means breadth-first search. Think of it as a waiting line of cells. The
start goes in first. The program checks it, then adds open neighbors to the
back of the line. Each cell joins only once.

“So it checks one-move possibilities before two-move possibilities, then
three, and so on. Every move in this game costs one step. That is why this
search gives a shortest route.”

Point to 0, the two cells marked 1, and then the cells marked 2.

“In the short code block, `waiting` is the list. `index` points to the next
cell to check. Increasing `index` moves forward through the list. New cells
are added at the end.”

The teaching examples use an open 3 by 3 grid. S is the start and H is the
exit. Each letter names a cell. The actual game levels are 12 by 12, with E
marking the exit. In the code, a cell is a (row, column) pair; the letters
are labels for the teaching diagram.
You do not need to explain the imports or every Python symbol to the audience.

## Slide 7: walk through the waiting line — 3:10–3:45

“After S is checked, A and B are waiting. A joined first, so A goes next.
Checking A adds C and D to the back. Now B, C, and D are waiting.

“Checking B adds F. It does not add D again, because D was already discovered
from A. That is why the next cells are C, D, and F.”

Point to the blue cells and ask someone which cell should be checked next.
The finished waiting-line display uses this exact example. Explain that
Python keeps checked entries in the list and moves the index past them.

## Slide 8: explain how the route comes back — 3:45–4:20

“When the search discovers a new cell, it remembers which cell led there.
That is the `previous` dictionary. It also stops the search from repeatedly
adding the same cell.

“When the search reaches the exit, it follows those links backward to the
start. It reverses that list to get the route in the correct order.

“The earlier diagram showed all the cells the search explored. This blue
path shows just one returned route. It has five cells but four moves,
because the first cell is the starting position.”

Point to `previous[cell] = current`, then `current = previous[current]`, then
`route.reverse()`. Those three lines connect the explanation to the program.

## Slide 9: explain a rejected gift — 4:20–4:50

“Here S already has a fixed wall on its right. A gift below it would block
both moves out. The middle picture is only a trial copy. The search finds no
route, so the program raises an error and never stores that gift in the real
board. The right picture shows the board unchanged.”

Point at the `None` check, the exception, and the gift insertion after it.
The insertion runs only if the search found a route. This small example is
also explained in the print pack and checked by the tests.

## Slide 10: explain Hint and finish — 4:50–5:40

“Hint tries each possible added gift on a temporary board. It runs BFS again
and keeps the legal placement with the biggest immediate increase.

“It only checks one added gift at a time. It can miss a plan that needs
several changes. A next step is to let classmates try the levels and use their
feedback to adjust the difficulty.

“The project has 33 passing tests for things like illegal moves, routes,
undo, scores, and animation. I used AI for algorithm brainstorming, Tkinter
research, help with code and debugging, tests, documentation, and artwork.

“Any questions? You can also try beating four extra steps with all five gifts.”

If asked about your contribution, describe your actual choices and changes.

## Extra slides: choose the one that answers the question

- Slide 11: why checking distance layers guarantees a shortest route when all moves cost one.
- Slide 12: parent arrows from H back to S, then the reversed forward route.
- Slide 13: actual level 1 trials adding zero, two, and four moves. These are separate trials.
- Slide 14: GameWindow, MazeBoard, and shortest_path responsibilities, with the main starting function.
- Slide 15: one animation callback, the requested delay, and cancelling it on Reset.
- Slide 16: a blocked-start test, expected exceptions, and the search/hint complexity.
- Slide 17: a click at x=54, y=90 becomes row 2, column 1.
- Slide 18: the successful click flow and the early return for an invalid edit.
- Slide 19: completed run, score, best-score update, and level unlocking.

Stop the main talk after slide 10. Keep the extra slides available for questions.
Avoid reading all 19 slides during a short presentation.

## Use the finished diagrams at the table

Invite a visitor to place a gift in the live game. Show the route before and
after that gift. The printed pages already contain the results and
explanations, so visitors can follow along without writing anything.

Point to S, then A, then B on the waiting-line display. Say which cells are
still waiting after each check. Follow the parent arrows to explain how the
program rebuilds the route. If someone wants to know which code does that,
point to the highlighted source lines beside the diagram.

For a quick interaction, let someone choose the next legal gift or predict
whether a click will be accepted. Immediately run it and explain the result.
The leaderboard is the only sheet meant for writing, to record real scores.

## Questions to be ready for

**Why BFS?** Every move costs one. BFS checks possibilities in increasing
move count, so it finds a route with the fewest moves. A different movement
cost would need a different shortest-path approach.

**Why not just pick a direction toward the exit?** The walls can force the
bot to move away from the exit before getting closer. A local direction
choice does not guarantee a route or the shortest one.

**Does BFS try every complete route?** No. It explores reachable cells and
records the first parent for each one. It does not list every possible route.

**What is the waiting line for?** It keeps first-discovered cells ahead of
later ones. Without that order, the search would not have the same guarantee.

**Why keep `previous`?** It avoids adding a discovered cell again and stores
the parent links used to reconstruct a route.

**Why use a copy when testing a gift?** An illegal trial should not change
the real walls. The program commits the gift only after it knows a route exists.

**Why subtract one from the route length?** Moving between two cells takes
one move. A route containing nine cells has eight moves.

**Does a longer animation mean a higher score?** The score depends on the
number of moves, not the timer delay. Slow and Fast only change playback speed.

**What do the classes do?** `MazeBoard` stores walls and checks game rules.
`GameWindow` draws the screen and handles clicks and animation.

**What happens if Reset is pressed during a run?** The window cancels the
pending `after` callback, clears the player walls, and returns the bot to S.
The saved best score remains.

**Does Hint find the best full arrangement?** No. It compares single added
gifts. It does not search combinations or recommend removing a gift.

**How do you know the levels can be passed?** Tests include legal layouts
that meet all three targets. Those examples do not establish the maximum score.

## A short practice check

Without looking at the notes, explain why a gift can be legal but score zero.
Then explain why a hint can find nothing useful even when you have gifts left.

Answers: a legal gift can leave the shortest route length unchanged. A hint
can find no positive gain from any single added gift, even if changing several
walls could help.
