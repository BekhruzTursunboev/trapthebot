"""Trap the Bot: place walls, keep an escape route, and force a detour."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from levels import LEVELS
from music import BackgroundMusic


def inside_board(size, cell):
    """Check that the row and column are both inside the grid."""
    row, col = cell
    return 0 <= row < size and 0 <= col < size


def shortest_path(size, start, goal, walls):
    """Return a shortest route including start and goal, or None if blocked.

    size is a positive integer; cells are (row, column) tuples.
    Each move costs one step. The wall set is not changed.
    """
    for cell in [start, goal]:
        if not inside_board(size, cell):
            return None
    if start in walls or goal in walls:
        return None
    waiting = [start]
    previous = {start: None}
    index = 0
    # Older discoveries go first.
    while index < len(waiting):
        current = waiting[index]
        index += 1
        if current == goal:
            route = []
            while current is not None:
                route.append(current)
                current = previous[current]
            route.reverse()
            return route
        row, col = current
        neighbors = [(row - 1, col), (row, col + 1),
                     (row + 1, col), (row, col - 1)]
        for cell in neighbors:
            if inside_board(size, cell):
                if cell not in walls and cell not in previous:
                    previous[cell] = current
                    waiting.append(cell)
    return None


def make_board(level_number):
    """Read the level's # and . map and create its MazeBoard."""
    if level_number < 0 or level_number >= len(LEVELS):
        raise ValueError("That level does not exist.")
    level = LEVELS[level_number]
    size = len(level["map"])
    walls = set()
    for row in range(size):
        if len(level["map"][row]) != size:
            raise ValueError("Each level must be a square grid.")
        for col in range(size):
            symbol = level["map"][row][col]
            if symbol == "#":
                walls.add((row, col))
            elif symbol != ".":
                raise ValueError("Level maps may only contain # and .")
    return MazeBoard(size, walls, level["wall_limit"])


def level_unlocked(level_number, best_scores):
    """All earlier levels must be passed before this level can be played."""
    if level_number < 0 or level_number >= len(LEVELS):
        return False
    for index in range(level_number):
        if best_scores[index] < LEVELS[index]["target"]:
            return False
    return True


def load_scores(filename):
    """Read one best score per line. -1 means the level has not been played."""
    empty_scores = [-1] * len(LEVELS)
    try:
        with open(filename, "r") as file:
            lines = file.read().splitlines()
        if len(lines) != len(LEVELS):
            raise ValueError("Wrong number of saved scores.")
        scores = []
        for line in lines:
            score = int(line)
            if score < -1:
                raise ValueError("Invalid saved score.")
            scores.append(score)
        return scores, ""
    except FileNotFoundError:
        return empty_scores, ""
    except (OSError, ValueError):
        return empty_scores, "Saved scores could not be read. Starting fresh."


def save_scores(filename, scores):
    """Write one score per line; return False if the file cannot be written."""
    try:
        with open(filename, "w") as file:
            for score in scores:
                file.write(str(score) + "\n")
        return True
    except OSError:
        return False


class MazeBoard:
    """Store walls, check gift placements, and find escape routes."""

    def __init__(self, size=12, fixed_walls=None, wall_limit=10):
        if type(size) is not int or size < 2 or size > 30:
            raise ValueError("Board size must be an integer from 2 to 30.")
        if type(wall_limit) is not int or wall_limit < 1:
            raise ValueError("The wall limit must be a positive integer.")
        self.size = size
        self.start = (0, 0)
        self.goal = (size - 1, size - 1)
        self.wall_limit = wall_limit
        if fixed_walls is None:
            fixed_walls = set()
        self.fixed_walls = set(fixed_walls)
        self.player_walls = set()
        self.changes = []
        for cell in self.fixed_walls:
            if not inside_board(size, cell):
                raise ValueError("A fixed wall is outside the board.")
        route = self.find_route()
        if route is None:
            raise ValueError("The starting board must have an escape route.")
        self.original_steps = len(route) - 1

    def all_walls(self):
        """Return a new set containing the fixed walls and gifts."""
        walls = self.fixed_walls.copy()
        walls.update(self.player_walls)
        return walls

    def find_route(self):
        """Find a shortest route for the current walls."""
        return shortest_path(self.size, self.start, self.goal, self.all_walls())

    def toggle_wall(self, cell):
        """Add or remove one gift; raise ValueError for an illegal edit."""
        if not inside_board(self.size, cell):
            raise ValueError("Click inside the board.")
        if cell == self.start or cell == self.goal or cell in self.fixed_walls:
            raise ValueError("The start, exit, and gray walls cannot be changed.")
        if cell in self.player_walls:
            self.player_walls.remove(cell)
        else:
            if len(self.player_walls) >= self.wall_limit:
                raise ValueError("All walls are used. Remove an orange wall first.")
            candidate = self.all_walls()
            candidate.add(cell)
            if shortest_path(self.size, self.start, self.goal, candidate) is None:
                raise ValueError("That wall would block the exit completely.")
            self.player_walls.add(cell)
        self.changes.append(cell)

    def undo(self):
        """Reverse the last edit, or return False if there is nothing to undo."""
        if len(self.changes) == 0:
            return False
        cell = self.changes.pop()
        if cell in self.player_walls:
            self.player_walls.remove(cell)
        else:
            self.player_walls.add(cell)
        return True

    def reset(self):
        """Clear gifts and undo history."""
        self.player_walls.clear()
        self.changes.clear()

    def find_hint(self):
        """Return (cell, extra_moves) for the best single added gift.

        Return (None, 0) if none helps. Leave the board and history unchanged.
        """
        current_steps = len(self.find_route()) - 1
        best_cell = None
        best_gain = 0
        if len(self.player_walls) >= self.wall_limit:
            return best_cell, best_gain
        walls = self.all_walls()
        for row in range(self.size):
            for col in range(self.size):
                cell = (row, col)
                if cell in walls or cell == self.start or cell == self.goal:
                    continue
                candidate = walls.copy()
                candidate.add(cell)
                route = shortest_path(self.size, self.start, self.goal, candidate)
                if route is None:
                    continue
                gain = len(route) - 1 - current_steps
                if gain > best_gain:
                    best_cell = cell
                    best_gain = gain
        return best_cell, best_gain


class GameWindow:
    """Draw the board and respond to clicks, buttons, and animation timers."""

    CELL = 36
    BACKGROUND = "#811f32"
    PANEL = "#fff9ef"

    def __init__(self, root, score_file=None):
        self.root = root
        self.music = BackgroundMusic(root)
        if score_file is None:
            score_file = Path(__file__).with_name("scores.txt")
        self.score_file = score_file
        self.best_scores, warning = load_scores(score_file)
        self.level_number = 0
        self.boards = {}
        self.animation_id = None
        self.running = False
        self.route = []
        self.hint_cell = None
        self.robot = (0, 0)
        self.step_index = 0
        self.mood = "ready"
        self.robot_images = {}
        self.portrait_images = {}
        self.level_text = tk.StringVar()
        self.wall_text = tk.StringVar()
        self.goal_text = tk.StringVar()
        self.best_text = tk.StringVar()
        self.result_text = tk.StringVar()
        self.message = tk.StringVar()
        self.speed = tk.StringVar(value="Normal")
        self.load_images()
        self.build_window()
        self.load_level(0)
        if warning:
            self.message.set(warning)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load_images(self):
        folder = Path(__file__).with_name("assets")
        self.art_images = {}
        # Keep references so Tkinter keeps displaying the images.
        for mood in ["ready", "running", "win"]:
            try:
                small = tk.PhotoImage(
                    master=self.root, file=folder / f"robot_{mood}.png")
                large = tk.PhotoImage(
                    master=self.root, file=folder / f"robot_{mood}_large.png")
                self.robot_images[mood] = small
                self.portrait_images[mood] = large
            except tk.TclError:
                pass
        for name in ["background", "santa", "run_button"]:
            try:
                self.art_images[name] = tk.PhotoImage(
                    master=self.root, file=folder / f"christmas_{name}.png")
            except tk.TclError:
                pass

    def build_window(self):
        self.root.title("Trap the Bot - Holiday Edition")
        self.root.configure(bg=self.BACKGROUND)
        self.content = tk.Frame(self.root, bg=self.BACKGROUND)
        self.content.pack(expand=True)
        if "background" in self.art_images:
            for surface in [self.root, self.content]:
                backdrop = tk.Label(
                    surface, image=self.art_images["background"], bd=0, bg=self.BACKGROUND)
                backdrop.place(x=0, y=0, relwidth=1, relheight=1)
                backdrop.lower()
        # Keep text readable in macOS dark mode.
        self.root.option_add("*Label.foreground", "#203047")
        self.root.option_add("*Button.background", self.PANEL)
        self.root.option_add("*Button.disabledForeground", "#888888")
        self.root.option_add("*Button.highlightBackground", self.PANEL)
        self.root.option_add("*Menubutton.highlightBackground", self.PANEL)
        self.root.resizable(True, True)
        self.root.minsize(820, 800)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.leave_fullscreen)
        self.build_header()
        frame = tk.Frame(self.content, bg=self.PANEL, padx=14, pady=14)
        frame.pack(padx=20, pady=8)
        self.canvas = tk.Canvas(
            frame, width=12 * self.CELL, height=12 * self.CELL,
            highlightthickness=1, highlightbackground="#d8cabb", background="white")
        self.canvas.grid(row=0, column=0, sticky="n")
        self.canvas.bind("<Button-1>", self.on_click)
        self.build_controls(frame)
        self.build_footer()

    def build_header(self):
        heading = tk.Frame(self.content, bg=self.BACKGROUND)
        heading.pack(fill="x", padx=20, pady=(16, 2))
        title_label = tk.Label(
            heading, text="Trap the Bot", font=("Arial", 29, "bold"),
            bg=self.BACKGROUND, fg="#fff9ef")
        title_label.pack(anchor="w")
        intro_label = tk.Label(
            heading,
            text="Santa Bot knows the shortest route. Make him work for it.",
            bg=self.BACKGROUND, fg="#f5d9cb", font=("Arial", 11))
        intro_label.pack(anchor="w", pady=(0, 8))
        level_label = tk.Label(
            heading, textvariable=self.level_text,
            font=("Arial", 11, "bold"), bg=self.BACKGROUND, fg="#f7d690")
        level_label.pack(anchor="w")

    def build_controls(self, frame):
        controls = tk.Frame(frame, bg=self.PANEL)
        controls.grid(row=0, column=1, padx=(20, 0), sticky="n")
        self.portrait = tk.Label(controls, bg=self.PANEL, text="Santa Bot")
        self.portrait.pack()
        for variable in [self.wall_text, self.goal_text, self.best_text]:
            info_label = tk.Label(
                controls, textvariable=variable, bg=self.PANEL,
                anchor="w", font=("Arial", 11))
            info_label.pack(fill="x", pady=1)
        score_label = tk.Label(
            controls, textvariable=self.result_text, justify="left",
            width=28, height=3, anchor="w", bg="#e5eee7", fg="#184e45",
            font=("Arial", 11, "bold"), padx=8, pady=5)
        score_label.pack(fill="x", pady=6)
        self.build_buttons(controls)
        speed_label = tk.Label(
            controls, text="Robot speed", bg=self.PANEL, font=("Arial", 10))
        speed_label.pack(pady=(3, 0))
        speed_menu = tk.OptionMenu(
            controls, self.speed, "Slow", "Normal", "Fast")
        speed_menu.configure(bg=self.PANEL, fg="#203047")
        speed_menu.pack(fill="x")
        legend_label = tk.Label(
            controls,
            text="S: start   E: exit\nGray: fixed wall\nOrange gift: your wall\n"
                 "Pale blue: visited route\nGold outline: hint",
            justify="left", bg=self.PANEL, fg="#52635d", font=("Arial", 9))
        legend_label.pack(anchor="w", pady=5)
        help_button = tk.Button(
            controls, text="How to Play", command=self.show_help)
        help_button.pack(fill="x")

    def build_buttons(self, controls):
        buttons = tk.Frame(controls, bg=self.PANEL)
        buttons.pack(fill="x")
        self.run_button = tk.Button(
            buttons, text="Run Bot", width=12, command=self.on_run,
            font=("Arial", 11, "bold"), bg=self.PANEL, fg="#184e45",
            activebackground="#236257", activeforeground="#fff9ef", relief="flat", bd=0)
        if "run_button" in self.art_images:
            self.run_button.configure(
                image=self.art_images["run_button"], compound="center",
                width=132, height=28, fg="#fff9ef")
        self.run_button.grid(row=0, column=0, padx=2, pady=3)
        reset_button = tk.Button(
            buttons, text="Reset Board", width=12, command=self.on_reset)
        reset_button.grid(row=0, column=1, padx=2, pady=3)
        self.undo_button = tk.Button(
            buttons, text="Undo", width=12, command=self.on_undo)
        self.undo_button.grid(row=1, column=0, padx=2, pady=3)
        self.hint_button = tk.Button(
            buttons, text="Hint", width=12, command=self.on_hint)
        self.hint_button.grid(row=1, column=1, padx=2, pady=3)

    def build_footer(self):
        footer = tk.Frame(self.content, bg=self.PANEL, padx=14, pady=8)
        footer.pack(fill="x", padx=20, pady=(2, 16))
        navigation = tk.Frame(footer, bg=self.PANEL)
        navigation.grid(row=0, column=0, sticky="w", pady=(5, 0))
        self.previous_button = tk.Button(
            navigation, text="Previous Level", command=self.previous_level)
        self.previous_button.pack(side="left", padx=8)
        self.next_button = tk.Button(
            navigation, text="Next Level", command=self.next_level)
        self.next_button.pack(side="left", padx=8)
        fullscreen_button = tk.Button(
            navigation, text="Full Screen", command=self.toggle_fullscreen)
        fullscreen_button.pack(side="left", padx=8)
        music_button = tk.Button(
            navigation, textvariable=self.music.label, command=self.music.toggle)
        music_button.pack(side="left", padx=8)
        message_label = tk.Label(
            footer, textvariable=self.message, bg=self.PANEL,
            wraplength=560, height=3, fg="#184e45", justify="left", anchor="w")
        message_label.grid(row=1, column=0, sticky="w", padx=8)
        if "santa" in self.art_images:
            santa = tk.Label(footer, image=self.art_images["santa"], bg=self.PANEL)
            santa.grid(row=0, column=1, rowspan=2, sticky="se", padx=(18, 0))
        footer.columnconfigure(0, weight=1)

    def toggle_fullscreen(self, event=None):
        fullscreen = self.root.attributes("-fullscreen")
        self.root.attributes("-fullscreen", not fullscreen)

    def leave_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", False)

    def load_level(self, number):
        if not level_unlocked(number, self.best_scores):
            self.message.set("Reach the current target to unlock the next level.")
            return
        self.stop_animation()
        self.level_number = number
        if number not in self.boards:
            self.boards[number] = make_board(number)
        self.board = self.boards[number]
        self.clear_preview()
        level = LEVELS[number]
        self.level_text.set(f"Level {number + 1} of 3  -  {level['name']}")
        self.goal_text.set(f"Target: {level['target']} extra steps")
        self.message.set("Click empty cells to add gifts. Click orange gifts to remove them.")
        self.draw()
        self.update_controls()

    def clear_preview(self):
        self.route = []
        self.step_index = 0
        self.robot = self.board.start
        self.hint_cell = None
        self.mood = "ready"
        self.show_score()

    def show_score(self):
        """Display route lengths and extra steps without saving a best score."""
        steps = len(self.board.find_route()) - 1
        extra = steps - self.board.original_steps
        summary = f"Original: {self.board.original_steps} steps\n"
        summary += f"Current: {steps} steps\n"
        summary += f"Extra steps: {extra}"
        self.result_text.set(summary)

    def draw(self):
        self.canvas.delete("all")
        trail = self.route[:self.step_index + 1]
        for row in range(self.board.size):
            for col in range(self.board.size):
                self.draw_cell(row, col, trail)
        self.draw_robot()
        remaining = self.board.wall_limit - len(self.board.player_walls)
        self.wall_text.set(f"Walls left: {remaining} / {self.board.wall_limit}")
        if self.mood in self.portrait_images:
            self.portrait.configure(image=self.portrait_images[self.mood], text="")

    def draw_cell(self, row, col, trail):
        cell = (row, col)
        color = "#fffdf7"
        if (row + col) % 2 == 1:
            color = "#f7f2e7"
        text = ""
        if cell in trail:
            color = "#d6edf8"
        if cell in self.board.fixed_walls:
            color = "#8898a4"
        if cell in self.board.player_walls:
            color = "#eda64b"
        if cell == self.board.start:
            text = "S"
        if cell == self.board.goal:
            color = "#8bd3b0"
            text = "E"
        x = col * self.CELL
        y = row * self.CELL
        self.canvas.create_rectangle(
            x, y, x + self.CELL, y + self.CELL, fill=color, outline="#e2dace")
        if cell in self.board.fixed_walls:
            self.canvas.create_line(
                x + 3, y + 4, x + 33, y + 4, fill="#edf1f1", width=3)
            self.canvas.create_line(
                x + 33, y + 7, x + 33, y + 33, fill="#70818e", width=2)
        if cell in self.board.player_walls:
            self.canvas.create_rectangle(
                x + 4, y + 5, x + 31, y + 32, fill="#e99a3d", outline="#c77b2b")
            self.canvas.create_line(
                x + 18, y + 2, x + 18, y + 34, fill="#fff1cf", width=3)
            self.canvas.create_line(
                x + 2, y + 15, x + 34, y + 15, fill="#fff1cf", width=3)
            self.canvas.create_oval(
                x + 9, y + 5, x + 18, y + 13, outline="#fff1cf", width=2)
            self.canvas.create_oval(
                x + 18, y + 5, x + 27, y + 13, outline="#fff1cf", width=2)
        if text:
            self.canvas.create_text(
                x + 18, y + 18, text=text,
                font=("Arial", 12, "bold"), fill="#203047")
        if cell == self.hint_cell:
            self.canvas.create_rectangle(
                x + 3, y + 3, x + 33, y + 33, outline="#d29b00", width=3)

    def draw_robot(self):
        row, col = self.robot
        x = col * self.CELL
        y = row * self.CELL
        if self.mood in self.robot_images:
            self.canvas.create_image(x + 18, y + 18, image=self.robot_images[self.mood])
        else:
            self.canvas.create_rectangle(
                x + 5, y + 7, x + 31, y + 29,
                fill="#3677ce", outline="#235898", width=2)
            self.canvas.create_oval(x + 10, y + 12, x + 14, y + 16, fill="white")
            self.canvas.create_oval(x + 22, y + 12, x + 26, y + 16, fill="white")

    def update_controls(self):
        state = "normal"
        if self.running:
            state = "disabled"
        self.run_button.configure(state=state)
        self.hint_button.configure(state=state)
        self.undo_button.configure(state=state)
        if len(self.board.changes) == 0:
            self.undo_button.configure(state="disabled")
        self.previous_button.configure(state="normal")
        if self.level_number == 0:
            self.previous_button.configure(state="disabled")
        self.next_button.configure(state="disabled")
        if level_unlocked(self.level_number + 1, self.best_scores):
            self.next_button.configure(state="normal")
        best = self.best_scores[self.level_number]
        if best == -1:
            self.best_text.set("Best score: not played yet")
        else:
            self.best_text.set(f"Best score: {best} extra steps")

    def on_click(self, event):
        if self.running:
            self.message.set("The robot is running. Wait, or press Reset Board.")
            return
        cell = (event.y // self.CELL, event.x // self.CELL)
        try:
            self.board.toggle_wall(cell)
        except ValueError as error:
            self.message.set(str(error))
            return
        self.clear_preview()
        self.message.set("Score preview updated. Run Bot to record this score.")
        self.draw()
        self.update_controls()

    def on_run(self):
        if self.running:
            return
        self.clear_preview()
        self.route = self.board.find_route()
        if self.route is None:
            self.route = []
            self.message.set("No route found. Remove a wall or reset the board.")
            return
        self.running = True
        self.mood = "running"
        self.message.set("Santa Bot is following his shortest route...")
        self.update_controls()
        self.animate_step()

    def animate_step(self):
        self.animation_id = None
        if not self.running:
            return
        self.robot = self.route[self.step_index]
        self.draw()
        steps = len(self.route) - 1
        self.result_text.set(f"Walking: {self.step_index} / {steps} steps")
        if self.step_index == len(self.route) - 1:
            self.finish_run()
        else:
            self.step_index += 1
            delays = {"Slow": 180, "Normal": 90, "Fast": 25}
            self.animation_id = self.root.after(delays[self.speed.get()], self.animate_step)

    def finish_run(self):
        self.running = False
        steps = len(self.route) - 1
        score = steps - self.board.original_steps
        self.show_score()
        target = LEVELS[self.level_number]["target"]
        if score >= target:
            self.mood = "win"
            if self.level_number == len(LEVELS) - 1:
                self.message.set(
                    "You passed all three levels! Try again to improve your best scores.")
            else:
                self.message.set(
                    "Target reached! Next Level is unlocked. Can you make an even longer route?")
        else:
            self.mood = "ready"
            missing = target - score
            self.message.set(
                f"Santa escaped! Add {missing} more extra steps to reach the target.")
        if score > self.best_scores[self.level_number]:
            self.best_scores[self.level_number] = score
            if not save_scores(self.score_file, self.best_scores):
                self.message.set("This run counts, but best scores could not be saved to disk.")
        self.draw()
        self.update_controls()

    def stop_animation(self):
        if self.animation_id is not None:
            self.root.after_cancel(self.animation_id)
            self.animation_id = None
        self.running = False

    def on_reset(self):
        self.stop_animation()
        self.board.reset()
        self.clear_preview()
        self.message.set("Board reset. Your saved best score is kept.")
        self.draw()
        self.update_controls()

    def on_undo(self):
        if self.running:
            return
        if self.board.undo():
            self.clear_preview()
            self.message.set("Undid the last wall change.")
            self.draw()
            self.update_controls()

    def on_hint(self):
        if self.running:
            return
        self.hint_cell, gain = self.board.find_hint()
        if len(self.board.player_walls) >= self.board.wall_limit:
            self.message.set("Remove a wall first so the hint can suggest a new one.")
        elif self.hint_cell is None:
            self.message.set("No single added wall makes a longer route. Try moving a few walls.")
        else:
            self.message.set(
                f"Try the yellow cell: that gift adds {gain} steps to the current route.")
        self.draw()

    def previous_level(self):
        self.load_level(self.level_number - 1)

    def next_level(self):
        self.load_level(self.level_number + 1)

    def show_help(self):
        instructions = "Click an empty cell to add a gift wall. "
        instructions += "Click an orange gift to remove it.\n\n"
        instructions += "Run Bot shows the shortest escape route. "
        instructions += "Your score is the extra steps compared with the original board. "
        instructions += "Reach the target to unlock the next level.\n\n"
        instructions += "You cannot change gray walls, the start, or the exit, "
        instructions += "or block the exit completely. "
        instructions += "Reset stops the robot and clears your walls. "
        instructions += "Undo reverses one wall change. "
        instructions += "Hint suggests one useful wall; it does not solve the whole level."
        messagebox.showinfo("How to Play", instructions, parent=self.root)

    def close(self):
        self.stop_animation()
        self.music.stop()
        self.root.destroy()


def main():
    root = tk.Tk()
    game = GameWindow(root)
    game.music.start()
    root.mainloop()


if __name__ == "__main__":
    main()
