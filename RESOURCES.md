# AI Use and External Resources Disclosure

Bekhruz Tursunbaev, INFOSCI 102. Project: Trap the Bot.

I chose this project and presented it at the class showcase on December 9,
2026. I asked for the Christmas theme, red textured background, standing
Santa, quiet bell music, and full-screen controls. I also asked to keep the
game rules unchanged while improving its appearance.

## AI assistance

- **OpenAI Codex:** exploring Canvas drawing, PhotoImage, mouse coordinates,
  and Tkinter timers; planning the separation between the board rules and
  the window; Python implementation and cleanup, debugging, tests, and
  project notes.
  The specific model version was not recorded in the project history.
- **OpenAI image generation:** robot expressions, Christmas backgrounds,
  Santa illustrations, and presentation artwork. The tool did not expose
  its model name. The images are included with the project.

The game does not contact an AI service when it runs. The route search is
ordinary Python breadth-first search. Artwork prompts and preparation notes
are in [assets/GRAPHICS.md](assets/GRAPHICS.md),
[assets/README.md](assets/README.md), and [demo/ARTWORK.md](demo/ARTWORK.md).

## Course materials and other resources

- INFOSCI 102 lecture examples informed the use of classes, Tkinter widgets
  and events, animation timers, image references, exceptions, and small
  helper functions. The program design material also informed the short
  function specifications and tests.
- [Python Tkinter documentation](https://docs.python.org/3/library/tkinter.html):
  widget, image, event, and timer APIs.
- [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html):
  starting and stopping the optional macOS audio player without waiting for
  the whole song to finish.
- [Earshot](https://github.com/Leonxlnx/earshot): generated the glockenspiel
  note used to render the instrumental music. Earshot runs locally; it is
  not needed to play the supplied WAV file.
- [The One Horse Open Sleigh, Library of Congress](https://www.loc.gov/item/2023812429/):
  historical source for the Jingle Bells melody. The included bell-tone
  arrangement was rendered for this project. No commercial recording was used.

[Pillow](https://pillow.readthedocs.io/), [NumPy](https://numpy.org/), and
[FFmpeg](https://ffmpeg.org/) were used while preparing images and audio. Their
outputs are bundled, so players do not need those tools. Details of the
music arrangement are in [assets/MUSIC.md](assets/MUSIC.md).
