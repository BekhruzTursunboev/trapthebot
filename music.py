"""Play the background loop without blocking the Tkinter window."""

from pathlib import Path
import shutil
import subprocess
import tkinter as tk


class BackgroundMusic:
    """Keep the optional macOS music player separate from the game rules."""

    def __init__(self, root):
        self.root = root
        self.filename = Path(__file__).with_name("assets") / "christmas_music.wav"
        self.player = shutil.which("afplay")
        self.process = None
        self.timer = None
        self.enabled = False
        self.label = tk.StringVar(master=root, value="Music: off")

    def start(self):
        if self.enabled:
            return
        if self.player is None or not self.filename.exists():
            self.label.set("Music unavailable")
            return
        self.enabled = True
        self.label.set("Music: on")
        self.play_loop()

    def play_loop(self):
        self.timer = None
        if not self.enabled:
            return
        if self.process is not None:
            result = self.process.poll()
            if result is not None and result != 0:
                self.stop()
                self.label.set("Music unavailable")
                return
        if self.process is None or self.process.poll() is not None:
            try:
                self.process = subprocess.Popen(
                    [self.player, "-v", "0.6", str(self.filename)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                self.stop()
                self.label.set("Music unavailable")
                return
        self.timer = self.root.after(250, self.play_loop)

    def stop(self):
        self.enabled = False
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            self.process.wait()
        self.process = None
        self.label.set("Music: off")

    def toggle(self):
        if self.enabled:
            self.stop()
        else:
            self.start()
