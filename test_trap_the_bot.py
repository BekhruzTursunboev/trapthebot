"""Check routes, gift rules, hints, level unlocks, and saved scores."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from trap_the_bot import (MazeBoard, shortest_path, make_board, level_unlocked,
                          load_scores, save_scores)
from levels import LEVELS


# Each list stays within its level's gift budget and reaches the target score.
SOLUTIONS = [
    [(1, 5), (2, 6), (4, 2), (8, 6), (9, 4)],
    [(0, 1), (0, 2), (0, 6), (1, 4), (1, 8), (3, 10), (4, 8)],
    [(0, 6), (1, 0), (1, 4), (1, 10), (2, 10),
     (3, 1), (3, 3), (7, 4), (9, 9), (10, 3)],
]


class PathfindingTests(unittest.TestCase):
    def test_empty_grid_has_shortest_length_and_adjacent_steps(self):
        route = shortest_path(5, (0, 0), (4, 4), set())
        self.assertEqual(len(route) - 1, 8)
        self.assertEqual(route[0], (0, 0))
        self.assertEqual(route[-1], (4, 4))
        for index in range(1, len(route)):
            previous_cell = route[index - 1]
            next_cell = route[index]
            row_change = abs(previous_cell[0] - next_cell[0])
            col_change = abs(previous_cell[1] - next_cell[1])
            self.assertEqual(row_change + col_change, 1)

    def test_unreachable_exit_returns_none(self):
        self.assertIsNone(shortest_path(3, (0, 0), (2, 2), {(0, 1), (1, 0)}))

    def test_endpoints_must_be_inside_and_unblocked(self):
        self.assertIsNone(shortest_path(3, (-1, 0), (2, 2), set()))
        self.assertIsNone(shortest_path(3, (0, 0), (3, 2), set()))
        self.assertIsNone(shortest_path(3, (0, 0), (2, 2), {(2, 2)}))

    def test_wall_can_force_a_longer_route(self):
        fixed_walls = set()
        for row in range(4):
            fixed_walls.add((row, 1))
        board = MazeBoard(5, fixed_walls)
        board.toggle_wall((4, 3))
        route = board.find_route()
        self.assertEqual(len(route) - 1 - board.original_steps, 2)
        for cell in route:
            self.assertNotIn(cell, board.all_walls())


class WallRuleTests(unittest.TestCase):
    def test_blocking_placement_is_rejected_without_changing_board(self):
        board = MazeBoard(3, {(0, 1)})
        with self.assertRaises(ValueError):
            board.toggle_wall((1, 0))
        self.assertEqual(board.player_walls, set())
        self.assertIsNotNone(board.find_route())

    def test_wall_limit_removal_and_reset(self):
        board = MazeBoard(5, set(), wall_limit=1)
        board.toggle_wall((1, 1))
        with self.assertRaises(ValueError):
            board.toggle_wall((1, 2))
        board.toggle_wall((1, 1))
        board.toggle_wall((1, 2))
        board.reset()
        self.assertEqual(board.player_walls, set())
        self.assertEqual(len(board.find_route()) - 1, board.original_steps)

    def test_protected_and_outside_cells_are_rejected(self):
        board = MazeBoard(5, {(1, 1)})
        for cell in (board.start, board.goal, (1, 1), (-1, 0), (5, 0)):
            with self.subTest(cell=cell):
                with self.assertRaises(ValueError):
                    board.toggle_wall(cell)

    def test_invalid_starting_board_is_rejected(self):
        with self.assertRaises(ValueError):
            MazeBoard(3, {(0, 1), (1, 0)})

    def test_failed_move_is_not_added_to_undo_history(self):
        board = MazeBoard(3, {(0, 1)})
        with self.assertRaises(ValueError):
            board.toggle_wall((1, 0))
        self.assertFalse(board.undo())

    def test_undo_restores_both_adding_and_removing(self):
        board = MazeBoard(5, set())
        for cell in [(1, 1), (2, 2), (1, 1)]:
            board.toggle_wall(cell)
        self.assertEqual(board.player_walls, {(2, 2)})
        board.undo()
        self.assertEqual(board.player_walls, {(1, 1), (2, 2)})
        board.undo()
        self.assertEqual(board.player_walls, {(1, 1)})
        board.undo()
        self.assertEqual(board.player_walls, set())
        self.assertFalse(board.undo())

    def test_constructor_does_not_modify_callers_wall_set(self):
        walls = {(1, 1)}
        board = MazeBoard(5, walls)
        walls.add((2, 2))
        self.assertNotIn((2, 2), board.fixed_walls)


class LevelAndHintTests(unittest.TestCase):
    def test_every_target_has_a_legal_solution_within_its_budget(self):
        for index, solution in enumerate(SOLUTIONS):
            with self.subTest(level=index + 1):
                board = make_board(index)
                for cell in solution:
                    board.toggle_wall(cell)
                route = board.find_route()
                self.assertIsNotNone(route)
                self.assertLessEqual(len(board.player_walls), board.wall_limit)
                score = len(route) - 1 - board.original_steps
                self.assertGreaterEqual(score, LEVELS[index]['target'])

    def test_unlocking_requires_all_previous_targets(self):
        self.assertTrue(level_unlocked(0, [-1, -1, -1]))
        self.assertFalse(level_unlocked(1, [-1, -1, -1]))
        self.assertTrue(level_unlocked(1, [4, -1, -1]))
        self.assertFalse(level_unlocked(2, [4, 9, -1]))
        self.assertTrue(level_unlocked(2, [4, 10, -1]))
        self.assertFalse(level_unlocked(2, [-1, 100, 100]))
        self.assertFalse(level_unlocked(3, [100, 100, 100]))

    def test_hint_is_useful_and_does_not_change_the_board(self):
        board = make_board(0)
        before = board.player_walls.copy()
        route_before = len(board.find_route())
        cell, gain = board.find_hint()
        self.assertIsNotNone(cell)
        self.assertGreater(gain, 0)
        self.assertEqual(board.player_walls, before)
        self.assertEqual(board.changes, [])
        board.toggle_wall(cell)
        self.assertEqual(len(board.find_route()) - route_before, gain)

    def test_hint_handles_no_improvement_and_full_budget(self):
        board = MazeBoard(3, set(), wall_limit=1)
        self.assertEqual(board.find_hint(), (None, 0))
        board.toggle_wall((1, 1))
        self.assertEqual(board.find_hint(), (None, 0))


class SavedScoreTests(unittest.TestCase):
    def test_missing_file_and_round_trip(self):
        with TemporaryDirectory() as folder:
            filename = Path(folder) / 'scores.txt'
            self.assertEqual(load_scores(filename), ([-1, -1, -1], ''))
            self.assertTrue(save_scores(filename, [4, 10, 18]))
            self.assertEqual(load_scores(filename), ([4, 10, 18], ''))

    def test_invalid_files_start_fresh_with_a_message(self):
        with TemporaryDirectory() as folder:
            filename = Path(folder) / 'scores.txt'
            for contents in ['oops', '1\n2\n', '1\n2\n-2\n']:
                filename.write_text(contents)
                scores, message = load_scores(filename)
                self.assertEqual(scores, [-1, -1, -1])
                self.assertTrue(message)

    def test_saving_failure_is_reported(self):
        with TemporaryDirectory() as folder:
            self.assertFalse(save_scores(Path(folder) / 'missing' / 'scores.txt', [0, 0, 0]))


if __name__ == "__main__":
    unittest.main()
