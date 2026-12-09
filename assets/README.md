# Santa Bot artwork

Generated for this project with OpenAI's built-in image generation tool.
The original source sheet is `santa_robot_sheet.png`, with three expressions from left
to right: ready, nervous/running, happy/winning.

Generation brief: a transparent horizontal sprite sheet with three equally
sized square frames showing the same adorable teal robot face wearing a red
Santa hat, navy face screen, cream LED eyes, bold clean 2D outlines, no text,
and consistent scale. Use a friendly ready face, a surprised running face,
and a cheerful winning face. Keep the design readable as a tiny game icon.

Each frame was cropped, resized, and centered on a transparent PNG canvas.
`robot_ready.png`, `robot_running.png`, and `robot_win.png` are 32 by 32 pixels
for the board. The `_large.png` versions are now 64 by 64 for the side panel.
Pillow was used only to prepare these files; players do not need Pillow.

The December 8 refresh uses `santa_robot_sheet_v2.png` for the active faces,
plus a red textured background and a standing Santa at the bottom right.
[The new assets and exact generation prompts](GRAPHICS.md) are documented here.

The orange gift walls and the rest of the board are drawn by Python code.
If the robot PNGs are missing, the game draws a simple robot face instead.
