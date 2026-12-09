"""Check music controls without playing sound."""

import unittest
from unittest.mock import Mock, patch
from music import BackgroundMusic


class MusicTests(unittest.TestCase):
    def setUp(self):
        self.root = Mock()
        self.root.after.return_value = "music-timer"
        self.label = Mock()
        with patch("music.tk.StringVar", return_value=self.label):
            self.music = BackgroundMusic(self.root)
        self.music.player = "afplay"
        self.process = Mock()
        self.process.poll.return_value = None

    def test_missing_player_leaves_music_off(self):
        self.music.player = None
        with patch("music.subprocess.Popen") as launch:
            self.music.start()
        launch.assert_not_called()
        self.assertFalse(self.music.enabled)
        self.root.after.assert_not_called()
        self.label.set.assert_called_with("Music unavailable")

    def test_missing_file_leaves_music_off(self):
        with patch("music.Path.exists", return_value=False):
            with patch("music.subprocess.Popen") as launch:
                self.music.start()
        launch.assert_not_called()
        self.assertFalse(self.music.enabled)

    def test_toggle_stops_playback_and_cancels_the_timer(self):
        with patch("music.subprocess.Popen", return_value=self.process):
            self.music.toggle()
        self.assertTrue(self.music.enabled)
        self.music.toggle()
        self.process.terminate.assert_called_once()
        self.process.wait.assert_called_once()
        self.root.after_cancel.assert_called_once_with("music-timer")
        self.assertIsNone(self.music.process)
        self.assertIsNone(self.music.timer)
        self.assertFalse(self.music.enabled)

    def test_finished_track_starts_again(self):
        with patch("music.subprocess.Popen", return_value=self.process) as launch:
            self.music.start()
            self.process.poll.return_value = 0
            self.music.play_loop()
        self.assertEqual(launch.call_count, 2)
        self.assertTrue(self.music.enabled)
        self.music.stop()

    def test_playback_failure_stops_instead_of_restarting(self):
        with patch("music.subprocess.Popen", return_value=self.process) as launch:
            self.music.start()
            self.process.poll.return_value = 1
            self.music.play_loop()
        launch.assert_called_once()
        self.assertFalse(self.music.enabled)
        self.assertIsNone(self.music.timer)
        self.label.set.assert_called_with("Music unavailable")

    def test_launch_error_keeps_the_game_running(self):
        with patch("music.subprocess.Popen", side_effect=OSError("No audio device")):
            self.music.start()
        self.assertFalse(self.music.enabled)
        self.assertIsNone(self.music.process)
        self.root.after.assert_not_called()
        self.label.set.assert_called_with("Music unavailable")


if __name__ == "__main__":
    unittest.main()
