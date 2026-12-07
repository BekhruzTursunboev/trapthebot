"""Trap the Bot: place walls, keep an escape route, and force a detour."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from levels import LEVELS


def shortest_path(size, start, goal, walls):
    """Return a shortest grid route, or None when the exit cannot be reached."""
    for row, col in [start, goal]:
        if not (0 <= row < size and 0 <= col < size):
            return None
    if start in walls or goal in walls:
        return None
    waiting = [start]
    previous = {start: None}
    index = 0
    # index marks the next cell to check; new cells join the end of waiting.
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
            neighbor_row, neighbor_col = cell
            if 0 <= neighbor_row < size and 0 <= neighbor_col < size:
                if cell not in walls and cell not in previous:
                    # Remember the cell we came from so we can rebuild the route.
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
        for row, col in self.fixed_walls:
            if not (0 <= row < size and 0 <= col < size):
                raise ValueError("A fixed wall is outside the board.")
        route = self.find_route()
        if route is None:
            raise ValueError("The starting board must have an escape route.")
        self.original_steps = len(route) - 1

    def all_walls(self):
        walls = self.fixed_walls.copy()
        walls.update(self.player_walls)
        return walls

    def find_route(self):
        return shortest_path(self.size, self.start, self.goal, self.all_walls())

    def toggle_wall(self, cell):
        row, col = cell
        if not (0 <= row < self.size and 0 <= col < self.size):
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
        if len(self.changes) == 0:
            return False
        # Remove the last added gift, or put back the last removed gift.
        cell = self.changes.pop()
        if cell in self.player_walls:
            self.player_walls.remove(cell)
        else:
            self.player_walls.add(cell)
        return True

    def reset(self):
        self.player_walls.clear()
        self.changes.clear()

    def find_hint(self):
        """Try one gift in each open cell and keep the largest step increase."""
        current_steps = len(self.find_route()) - 1
        best_cell = None
        best_gain = 0
        if len(self.player_walls) >= self.wall_limit:
            return best_cell, best_gain
        walls = self.all_walls()
        for row in range(self.size):
            for col in range(self.size):
                cell = (row, col)
                if cell not in walls and cell != self.start and cell != self.goal:
                    candidate = walls.copy()
                    candidate.add(cell)
                    route = shortest_path(self.size, self.start, self.goal, candidate)
                    if route is not None:
                        gain = len(route) - 1 - current_steps
                        if gain > best_gain:
                            best_cell = cell
                            best_gain = gain
        return best_cell, best_gain


class GameWindow:
    """Draw the board and respond to clicks, buttons, and animation timers."""

    CELL = 36
    BACKGROUND = "#f7f4ed"

    def __init__(self, root, score_file=None):
        self.root = root
        if score_file is None:
            score_file = Path(__file__).with_name("scores.txt")
        self.score_file = score_file
        self.best_scores, warning = load_scores(score_file)
        self.level_number = 0
        self.boards = {}  # Each level number points to its MazeBoard object.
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
        # These dictionaries keep the images alive after this method returns.
        for mood in ["ready", "running", "win"]:
            try:
                small = tk.PhotoImage(master=self.root,
                                      file=folder / ("robot_" + mood + ".png"))
                large = tk.PhotoImage(master=self.root,
                                      file=folder / ("robot_" + mood + "_large.png"))
                self.robot_images[mood] = small
                self.portrait_images[mood] = large
            except tk.TclError:
                # draw() makes a blue face if these PNGs cannot be loaded.
                pass

    def build_window(self):
        self.root.title("Trap the Bot - Holiday Edition")
        self.root.configure(bg=self.BACKGROUND)
        # Mac dark mode can otherwise put white label text on this cream background.
        self.root.option_add("*Label.foreground", "#203047")
        self.root.option_add("*Button.background", self.BACKGROUND)
        self.root.option_add("*Button.disabledForeground", "#888888")
        self.root.option_add("*Button.highlightBackground", self.BACKGROUND)
        self.root.option_add("*Menubutton.highlightBackground", self.BACKGROUND)
        self.root.resizable(False, False)
        title_label = tk.Label(
            self.root, text="Trap the Bot", font=("Arial", 25, "bold"),
            bg=self.BACKGROUND, fg="#184e45")
        title_label.pack(pady=(14, 3))
        intro_label = tk.Label(
            self.root,
            text="Santa Bot knows the shortest route. Make him work for it.",
            bg=self.BACKGROUND, fg="#52635d")
        intro_label.pack()
        level_label = tk.Label(
            self.root, textvariable=self.level_text,
            font=("Arial", 12, "bold"), bg=self.BACKGROUND)
        level_label.pack(pady=(10, 4))
        frame = tk.Frame(self.root, bg=self.BACKGROUND)
        frame.pack(padx=20, pady=8)
        self.canvas = tk.Canvas(
            frame, width=12 * self.CELL, height=12 * self.CELL,
            highlightthickness=0, background="white")
        self.canvas.grid(row=0, column=0, sticky="n")
        self.canvas.bind("<Button-1>", self.on_click)
        controls = tk.Frame(frame, bg=self.BACKGROUND)
        controls.grid(row=0, column=1, padx=(20, 0), sticky="n")
        self.portrait = tk.Label(controls, bg=self.BACKGROUND, text="Santa Bot")
        self.portrait.pack(pady=(0, 3))
        for variable in [self.wall_text, self.goal_text, self.best_text]:
            info_label = tk.Label(
                controls, textvariable=variable, bg=self.BACKGROUND,
                anchor="w", font=("Arial", 11))
            info_label.pack(fill="x", pady=2)
        score_label = tk.Label(
            controls, textvariable=self.result_text, justify="left",
            width=28, height=3, anchor="w", bg=self.BACKGROUND)
        score_label.pack(pady=(7, 8))
        buttons = tk.Frame(controls, bg=self.BACKGROUND)
        buttons.pack(fill="x")
        self.run_button = tk.Button(
            buttons, text="Run Bot", width=12, command=self.on_run)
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
        speed_label = tk.Label(
            controls, text="Robot speed", bg=self.BACKGROUND)
        speed_label.pack(pady=(7, 0))
        speed_menu = tk.OptionMenu(
            controls, self.speed, "Slow", "Normal", "Fast")
        speed_menu.pack(fill="x")
        legend_label = tk.Label(
            controls,
            text="S: start   E: exit\nGray: fixed wall\nOrange gift: your wall\n"
                 "Pale blue: visited route\nYellow outline: hint",
            justify="left", bg=self.BACKGROUND, font=("Arial", 10))
        legend_label.pack(anchor="w", pady=9)
        help_button = tk.Button(
            controls, text="How to Play", command=self.show_help)
        help_button.pack(fill="x")
        navigation = tk.Frame(self.root, bg=self.BACKGROUND)
        navigation.pack(pady=5)
        self.previous_button = tk.Button(
            navigation, text="Previous Level", command=self.previous_level)
        self.previous_button.pack(side="left", padx=8)
        self.next_button = tk.Button(
            navigation, text="Next Level", command=self.next_level)
        self.next_button.pack(side="left", padx=8)
        message_label = tk.Label(
            self.root, textvariable=self.message, bg=self.BACKGROUND,
            wraplength=700, height=3, fg="#184e45")
        message_label.pack(padx=15, pady=(2, 10))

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
        self.level_text.set("Level " + str(number + 1) + " of 3  -  " + level["name"])
        self.goal_text.set("Target: " + str(level["target"]) + " extra steps")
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
        summary = "Original: " + str(self.board.original_steps) + " steps\n"
        summary += "Current: " + str(steps) + " steps\n"
        summary += "Extra steps: " + str(extra)
        self.result_text.set(summary)

    def draw(self):
        self.canvas.delete("all")
        trail = self.route[:self.step_index + 1]
        for row in range(self.board.size):
            for col in range(self.board.size):
                cell = (row, col)
                color = "#ffffff"
                text = ""
                if cell in trail:
                    color = "#d6edf8"
                if cell in self.board.fixed_walls:
                    color = "#8290a3"
                if cell in self.board.player_walls:
                    color = "#eda64b"
                if cell == self.board.start:
                    text = "S"
                if cell == self.board.goal:
                    color = "#8bd3b0"
                    text = "E"
                x = col * self.CELL
                y = row * self.CELL
                self.canvas.create_rectangle(x, y, x + self.CELL, y + self.CELL,
                                             fill=color, outline="#d5dce5")
                if cell in self.board.player_walls:
                    self.canvas.create_line(x + 18, y + 2, x + 18, y + 34, fill="#fff1cf", width=3)
                    self.canvas.create_line(x + 2, y + 15, x + 34, y + 15, fill="#fff1cf", width=3)
                if text:
                    self.canvas.create_text(x + 18, y + 18, text=text,
                                            font=("Arial", 12, "bold"), fill="#203047")
                if cell == self.hint_cell:
                    self.canvas.create_rectangle(x + 3, y + 3, x + 33, y + 33,
                                                 outline="#d29b00", width=3)
        row, col = self.robot
        x = col * self.CELL
        y = row * self.CELL
        if self.mood in self.robot_images:
            self.canvas.create_image(x + 18, y + 18, image=self.robot_images[self.mood])
        else:
            self.canvas.create_rectangle(x + 5, y + 7, x + 31, y + 29,
                                         fill="#3677ce", outline="#235898", width=2)
            self.canvas.create_oval(x + 10, y + 12, x + 14, y + 16, fill="white")
            self.canvas.create_oval(x + 22, y + 12, x + 26, y + 16, fill="white")
        remaining = self.board.wall_limit - len(self.board.player_walls)
        self.wall_text.set("Walls left: " + str(remaining) + " / " + str(self.board.wall_limit))
        if self.mood in self.portrait_images:
            self.portrait.configure(image=self.portrait_images[self.mood], text="")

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
            self.best_text.set("Best score: " + str(best) + " extra steps")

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
        self.result_text.set("Walking: " + str(self.step_index) + " / " + str(steps) + " steps")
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
                self.message.set("You passed all three levels! Try again to improve your best scores.")
            else:
                self.message.set("Target reached! Next Level is unlocked. Can you make an even longer route?")
        else:
            self.mood = "ready"
            self.message.set("Santa escaped! Add " + str(target - score) + " more extra steps to reach the target.")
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
            self.message.set("Try the yellow cell: that gift adds " + str(gain) + " steps to the current route.")
        self.draw()

    def previous_level(self):
        self.load_level(self.level_number - 1)

    def next_level(self):
        self.load_level(self.level_number + 1)

    def show_help(self):
        messagebox.showinfo("How to Play",
                            "Click an empty cell to add a gift wall. Click an orange gift to remove it.\n\n"
                            "Run Bot shows the shortest escape route. Your score is the extra steps "
                            "compared with the original board. Reach the target to unlock the next level.\n\n"
                            "You cannot change gray walls, the start, or the exit, or block the exit "
                            "completely. Reset stops the robot and clears your walls. Undo reverses "
                            "one wall change. Hint suggests one useful wall; it does not solve the whole level.",
                            parent=self.root)

    def close(self):
        self.stop_animation()
        self.root.destroy()


def main():
    root = tk.Tk()
    GameWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
