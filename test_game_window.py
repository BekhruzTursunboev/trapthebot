"""Integration checks using real Tkinter widgets and timer callbacks."""

import time
import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from trap_the_bot import GameWindow, load_scores
from test_trap_the_bot import SOLUTIONS


class GameWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.filename = Path(self.folder.name) / 'scores.txt'
        self.root = tk.Tk()
        self.root.withdraw()
        self.game = GameWindow(self.root, self.filename)
        self.game.speed.set('Fast')
        self.root.update()

    def tearDown(self):
        if self.root is not None:
            self.game.close()
        self.folder.cleanup()

    def click(self, cell):
        row, col = cell
        event = SimpleNamespace(x=col * self.game.CELL + 18,
                                y=row * self.game.CELL + 18)
        self.game.on_click(event)

    def finish_animation(self):
        deadline = time.monotonic() + 8
        while self.game.running and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.003)
        self.assertFalse(self.game.running, 'Animation did not finish in time.')

    def test_real_animation_unlocks_all_levels_and_saves_best_scores(self):
        self.assertEqual(str(self.game.next_button['state']), 'disabled')
        self.assertEqual(len(self.game.robot_images), 3)
        for level_number, solution in enumerate(SOLUTIONS):
            for cell in solution:
                self.click(cell)
            self.game.on_run()
            self.assertTrue(self.game.running)
            self.assertEqual(str(self.game.run_button['state']), 'disabled')
            self.finish_animation()
            self.assertEqual(self.game.robot, self.game.board.goal)
            self.assertEqual(self.game.mood, 'win')
            self.assertEqual(self.game.animation_id, None)
            if level_number < 2:
                self.assertEqual(str(self.game.next_button['state']), 'normal')
                self.game.next_level()
                self.assertEqual(self.game.level_number, level_number + 1)
        self.assertIn('passed all three', self.game.message.get())
        self.assertEqual(load_scores(self.filename)[0], self.game.best_scores)
        best = self.game.best_scores.copy()
        self.game.on_reset()
        self.game.on_run()
        self.finish_animation()
        self.assertEqual(self.game.best_scores, best)

    def test_reset_stops_a_run_and_prevents_clicks_during_animation(self):
        self.click((1, 1))
        self.game.on_run()
        scheduled = self.game.animation_id
        self.click((1, 2))
        self.assertEqual(self.game.board.player_walls, {(1, 1)})
        self.game.on_undo()
        self.game.on_hint()
        self.assertEqual(self.game.board.player_walls, {(1, 1)})
        self.game.on_reset()
        self.assertFalse(self.game.running)
        self.assertEqual(self.game.animation_id, None)
        self.assertEqual(self.game.board.player_walls, set())
        self.assertEqual(self.game.robot, self.game.board.start)
        with self.assertRaises(tk.TclError):
            self.root.tk.call('after', 'info', scheduled)
        self.assertFalse(self.filename.exists())

    def test_changing_level_cancels_the_old_animation(self):
        self.game.best_scores[0] = 4
        self.game.on_run()
        self.game.next_level()
        self.assertEqual(self.game.level_number, 1)
        self.assertFalse(self.game.running)
        self.assertEqual(self.game.route, [])
        self.assertEqual(self.game.robot, self.game.board.start)
        self.root.update()

    def test_illegal_click_undo_and_hint_feedback(self):
        self.click((0, 0))
        self.assertIn('cannot be changed', self.game.message.get())
        self.game.on_hint()
        self.assertIsNotNone(self.game.hint_cell)
        self.click(self.game.hint_cell)
        self.assertEqual(len(self.game.board.player_walls), 1)
        self.game.on_undo()
        self.assertEqual(self.game.board.player_walls, set())
        self.game.next_level()
        self.assertEqual(self.game.level_number, 0)

    def test_canvas_mouse_binding_and_button_commands(self):
        self.root.deiconify()
        self.root.update()
        self.game.canvas.event_generate('<Button-1>', x=54, y=54)
        self.root.update()
        self.assertEqual(self.game.board.player_walls, {(1, 1)})
        self.game.undo_button.invoke()
        self.assertEqual(self.game.board.player_walls, set())
        self.game.run_button.invoke()
        self.assertTrue(self.game.running)
        self.finish_animation()
        self.assertEqual(self.game.robot, self.game.board.goal)

    def test_score_preview_updates_without_recording_a_run(self):
        self.assertIn('Current: 22 steps', self.game.result_text.get())
        self.click((8, 6))
        self.assertIn('Current: 26 steps', self.game.result_text.get())
        self.assertIn('Extra steps: 4', self.game.result_text.get())
        self.assertEqual(self.game.best_scores, [-1, -1, -1])
        self.assertFalse(self.filename.exists())
        self.assertEqual(str(self.game.next_button['state']), 'disabled')
        self.game.on_undo()
        self.assertIn('Extra steps: 0', self.game.result_text.get())
        self.click((8, 6))
        self.game.on_reset()
        self.assertIn('Extra steps: 0', self.game.result_text.get())

    def test_level_switching_keeps_each_layout_and_undo_history(self):
        self.game.best_scores[0] = 4
        self.click((8, 6))
        first_board = self.game.board
        self.game.next_level()
        self.click((4, 8))
        self.game.previous_level()
        self.assertIs(self.game.board, first_board)
        self.assertEqual(self.game.board.player_walls, {(8, 6)})
        self.game.on_undo()
        self.assertEqual(self.game.board.player_walls, set())
        self.game.next_level()
        self.assertEqual(self.game.board.player_walls, {(4, 8)})

    def test_missing_art_still_leaves_a_playable_game(self):
        self.game.close()
        self.root = tk.Tk()
        self.root.withdraw()
        with patch('trap_the_bot.tk.PhotoImage', side_effect=tk.TclError('Missing art')):
            self.game = GameWindow(self.root, self.filename)
        self.assertEqual(self.game.robot_images, {})
        self.click((1, 1))
        self.assertEqual(len(self.game.board.player_walls), 1)

    def test_close_cancels_the_active_timer(self):
        self.game.on_run()
        self.game.close()
        self.assertEqual(self.game.animation_id, None)
        self.root = None


if __name__ == '__main__':
    unittest.main()
