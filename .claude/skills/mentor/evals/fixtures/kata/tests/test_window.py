import unittest

from exercises.window import best_window


class BestWindow(unittest.TestCase):
    def test_largest_window_is_first(self):
        self.assertEqual(best_window([5, 1, 1], 2), 6)

    def test_negative_numbers(self):
        self.assertEqual(best_window([-4, -1, -3], 1), -1)


if __name__ == "__main__":
    unittest.main()
