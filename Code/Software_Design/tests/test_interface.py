"""Integration checks for the submission's Tk controller and footer layout."""
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from checkers.app import Application
from checkers.model import Game, Piece


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tk display unavailable: {error}")
        self.root.withdraw()
        self.root.attributes("-alpha", 0)
        self.app = Application(self.root)
        self.app.opponent.set("Two players")
        self.errors = []
        self.root.report_callback_exception = lambda *error: self.errors.append(error)
        self.root.update()

    def tearDown(self):
        if hasattr(self, "root"):
            self.root.destroy()
        self.assertEqual(self.errors, [])

    def wait_until(self, condition, seconds=3):
        deadline = time.monotonic() + seconds
        while not condition() and time.monotonic() < deadline:
            self.root.update()
            time.sleep(.01)
        self.assertTrue(condition(), "Timed out waiting for the controller")

    def test_footer_and_board_at_supported_sizes(self):
        self.root.deiconify()
        for width, height in [(960, 760), (720, 560)]:
            with self.subTest(size=(width, height)):
                self.root.geometry(f"{width}x{height}")
                self.root.update()
                footer = next(widget for widget in self.root.winfo_children()
                              if widget.winfo_class() == "TLabel")
                board = self.app.view
                self.assertTrue(footer.winfo_ismapped())
                self.assertLessEqual(board.winfo_y() + board.winfo_height(),
                                     footer.winfo_y())
                self.assertLessEqual(footer.winfo_y() + footer.winfo_height(),
                                     self.root.winfo_height())
                for square in [(0, 0), (7, 7), (2, 4)]:
                    self.assertEqual(board.square_at(*board.center(square)), square)

    def test_chained_capture_finishes_game(self):
        self.app.reset(Game({(0, 0): Piece("White"), (1, 1): Piece("Black"),
                             (3, 3): Piece("Black")}, "White"))
        self.app.click((0, 0))
        self.app.click((2, 2))
        self.wait_until(lambda: not self.app.busy)
        self.assertEqual(self.app.game.forced, (2, 2))
        self.assertEqual(self.app.game.turn, "White")
        self.app.click((4, 4))
        self.wait_until(lambda: not self.app.busy)
        self.assertEqual(self.app.game.winner, "White")
        self.assertEqual(len(self.app.game.board), 1)
        self.assertIn("White wins", self.app.status.get())

    def test_reset_invalidates_animation(self):
        self.app.click((2, 2))
        self.app.click((3, 3))
        self.assertTrue(self.app.busy)
        self.app.new_game()
        deadline = time.monotonic() + .4
        while time.monotonic() < deadline:
            self.root.update()
            time.sleep(.01)
        self.assertEqual(self.app.game.board, Game.standard().board)
        self.assertFalse(self.app.busy)

    def test_controller_save_load_and_bad_file_preserves_game(self):
        self.app.reset(Game({(0, 0): Piece("White"), (1, 1): Piece("Black"),
                             (3, 3): Piece("Black")}, "White"))
        expected = dict(self.app.game.board)
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "position.json")
            with patch("checkers.app.filedialog.asksaveasfilename", return_value=path):
                self.app.save()
            self.assertTrue(Path(path).exists())
            self.app.new_game()
            with patch("checkers.app.filedialog.askopenfilename", return_value=path):
                self.app.load()
            self.assertEqual(self.app.game.board, expected)
            self.assertEqual(self.app.game.turn, "White")
            Path(path).write_text('{"version":1,"turn":"White","pieces":[]}')
            with patch("checkers.app.filedialog.askopenfilename", return_value=path),                  patch("checkers.app.messagebox.showerror") as error:
                self.app.load()
                error.assert_called_once()
            self.assertEqual(self.app.game.board, expected)

    def test_computer_reply_returns_turn(self):
        self.app.opponent.set("Computer Black")
        self.app.click((2, 2))
        self.app.click((3, 3))
        self.wait_until(lambda: self.app.game.turn == "Black" and not self.app.busy)
        self.wait_until(lambda: self.app.game.turn == "White" and not self.app.busy)
        self.assertEqual(len(self.app.game.board), 24)


if __name__ == "__main__":
    unittest.main()
