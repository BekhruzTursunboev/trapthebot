# AI Use and External Resources Disclosure

Trap the Bot, Holiday Edition. Bekhruz Tursunbaev. December 5, 2026.

## AI assistance

This version received substantial AI assistance. OpenAI Codex generated and
revised the Python implementation, tests, documentation, and demo materials
in response to my requests. It also ran checks and reviewed Canvas requirements.
This is not a claim that I independently typed or debugged every supplied line.

The assistant environment identifies its base model as GPT-6. An exact build
number is not exposed. Earlier ChatGPT/Codex exchanges helped with brainstorming,
proposal/progress-report drafts, and explanations. Exact model versions for
those earlier exchanges are not available in this project folder.

| Area | AI contribution |
| --- | --- |
| Ideas | Discussed possible projects and the reverse-maze game concept. |
| Code | Generated BFS, wall validation, classes, the interface, animation, score files, hints, and progression. |
| Debugging | Wrote tests for routes, invalid moves, timers, saved scores, and GUI behavior. Corrected hard-to-read text colors in Mac dark mode. |
| December 5 revision | Added immediate score previews and kept layouts while switching levels. |
| December 6 readability review | Revised comments and names, separated widget creation from placement, simplified test expressions, and added a syntax walkthrough. |
| Documentation | Drafted setup instructions, code explanations, this disclosure, prompts record, and demo notes. |
| Presentation | Generated slide-building code and helped plan an audience challenge. |

Automated checks are not classmate testing. This repository does not claim
that classmates have already tested the final game.

## Graphics

OpenAI's built-in image generation tool created the Santa Bot face sheet and
the cover illustration. The exact image-model version is not exposed. Pillow
cropped and resized the face sheet during preparation. Players do not need it.
The board and gift ribbons are drawn in Python.

The supplied files are in `assets/` and `demo/santa_maze_cover.png`. The cover
is an illustration, not a screenshot. Prompt details are in `PROMPTS.md`,
`assets/README.md`, and `demo/ARTWORK.md`.

## Student choices and contribution limits

The conversation records my choice to build an interactive game, my request
for simple Python I could explain, and my request for the Santa/holiday theme.
I asked the assistant to improve the game and prepare final materials.

No independently written student code or independently completed debugging
has been verified in this preparation session. The supplied implementation is
an AI-assisted working version. Practice exercises must not be claimed as
completed until I actually do them.

The course requires essential design, coding, and debugging to remain the
student's own. Disclosure alone does not establish that requirement. I am
responsible for understanding the code and accurately describing changes I
personally make.

## External resources

- [TkDocs Canvas](https://tkdocs.com/tutorial/canvas.html): drawing cells,
  images, and reacting to mouse events.
- [TkDocs Event Loop](https://tkdocs.com/tutorial/eventloop.html): using
  `after()` for animation without blocking other controls.
- [Red Blob Games, Breadth First Search](https://www.redblobgames.com/pathfinding/a-star/introduction.html#breadth-first-search):
  conceptual reference for exploring a grid, queues, and parent links.
- INFOSCI 102 GUI/MVC, animation, images, exceptions, and data-structure demos:
  reference for the level of Python syntax. Course files are not republished.
- [CMU 15-112 gallery](https://www.cs.cmu.edu/~112/gallery.html): discussed as
  inspiration when choosing a project. No gallery code or assets are included.
  The available record does not identify a specific gallery project as the
  source of the final reverse-maze design, so no author attribution is invented.

BFS is an established algorithm. The project does not claim to invent it or
to invent the whole reverse-maze genre. No third-party game code, dataset,
runtime API service, or model weights are required.

## Prompt record

`PROMPTS.md` preserves relevant visible requests and labels summaries. It is
not a complete transcript of every earlier exchange. Unavailable prompts,
model versions, personal contributions, and testing results are not invented.
