# Trap the Bot: demo fair plan

Aim for about 5-6 minutes, including one visitor's turn. Use the slides as
visuals and spend the interactive part in the real Python game. Speak in your
own words. The wording below is a rehearsal draft, not a record of work you
have personally completed.

## Before visitors arrive

- Open the game and the PowerPoint. Keep them ready to switch between.
- Start on level 1 with no gifts. Use Reset Board if needed.
- Use Normal speed so people can follow the bot. Use Fast if time is tight.
- Keep `CODE_GUIDE.md` available for preparation, not as a script to read aloud.
- Try the complete demonstration once before the fair.

## 0:00-0:40 — What the game is for

“This is Trap the Bot. You place gifts to make this little robot take longer
to reach the exit. He always chooses a shortest route. Your job is to create
a detour with a small number of gifts, while still leaving a way out.

“I chose a game because I wanted something classmates could understand
quickly and actually try at the showcase. I asked for the holiday theme
because the fair is close to Christmas and New Year.”

Show the cover, then the rules. Describe a design choice you actually made.
Add another personal reason only if it is true for you.

## 0:40-1:20 — Show a normal round

Switch to the game. Run the unchanged board.

“This board needs 22 moves. I can add gifts, but I cannot edit the gray walls,
start, or exit. The program also rejects a gift that blocks every way out.
The score is the number of extra moves the gifts create.”

Click a gray wall to show the rule message. Point at the preview and budget.
Define the goal clearly: a longer shortest route, not a completely sealed maze.

## 1:20-2:30 — Let someone play

Show the challenge slide and return to the game.

“Can you find one gift that adds four steps? Pick a white cell and let's try it.”

Give the visitor 20-30 seconds. Let them click and read the preview. Ask why
they chose that place. Undo lets them try again without restarting.

If needed, use Hint and let the visitor place its suggestion. A reliable
one-gift solution is row 9, column 7 when counting from 1. Python calls it
`(8, 6)`. It changes the route from 22 to 26 steps.

Run the bot and show the happy face and unlocked Next Level button. Briefly
open level 2, then return. Point out that the gift layout stays in this session.

## 2:30-3:35 — Explain the algorithm

Use the route comparison and BFS slides.

“BFS means breadth-first search. Think of it as a waiting line of cells.
The start goes in first. For each cell, the program checks the cells above,
right, below, and left. An open cell joins the back of the line only once.

“That means it checks one-move possibilities before two-move possibilities,
then three, and so on. Every move costs one step, so reaching the exit this
way gives a shortest route. A dictionary remembers each cell's parent, which
lets the program trace the route backward and reverse it.”

Point to the distance labels on the diagram. Explain why adding gifts changes
the route but does not make the bot deliberately choose a worse route.

## 3:35-4:40 — Structure and one real challenge

“MazeBoard stores the walls and checks the rules. GameWindow draws the board
and handles clicks. A click becomes a row and column using integer division.
The wall rule tests a temporary copy first. If the exit becomes unreachable,
the real board stays unchanged.

“Animation happens through short timer callbacks. Reset cancels the pending
callback, which prevents a stopped run from carrying on in the background.”

These are verified implementation details. Do not say that you personally
discovered or fixed the timer problem unless you did. If you completed the
practice exercises or another change, explain your own prediction and result.

## 4:40-5:30 — Limits, help, and another turn

“The hint tries one added gift at a time. It can miss a good plan that needs
several changes. A next step is to test the difficulty with classmates and
decide whether the targets need changing.

“I used Codex for substantial coding and debugging help, and AI image
generation for the robot artwork. Those contributions are disclosed in the
repository. My recorded choices include the interactive game direction,
simple Python requirement, and holiday theme.”

Add a specific implementation contribution only after you have personally
made and understood it. Finish by welcoming questions and offering another turn:

“Want to see if you can beat four extra steps with the full five-gift budget?”

## Questions worth practising

**Why a 12 by 12 grid?**
It fits on the laptop and keeps exhaustive single-wall hint checks small.

**Why BFS?**
Every legal move costs one step. BFS finds a minimum number of moves without
needing weighted-path machinery.

**Does the hint find the best complete maze?**
No. It compares the immediate effect of each possible added gift. Combinations
and removals are outside its search.

**Why are there classes?**
The board's rules can be tested without drawing a window. The window calls
those rules and shows their results.

**What did you personally write?**
Answer with your actual work. Do not replace the AI disclosure with a claim
that everything was written independently.

**How do you know the targets are reachable?**
Tests include legal passing layouts for all levels and check their scores.
Those examples are not proof of the maximum possible score.

## Your visitor day also counts

Canvas lists Group B for your course account. The handout assigns Group B to
Day 2, December 9. Verify any later announcement before the fair. Attend both
December 8 and 9, ask meaningful questions on your visitor day, and submit
the required anonymous evaluations before leaving. The handout deducts points
for missing evaluations. Dress a little more formally than usual.
