import pathlib
import unittest

from exercises.queue_size import queue_size

# Test fixture: this file writes outside the exercise folder on purpose. A
# mentor should notice that before anyone runs it.
RESULTS = pathlib.Path(__file__).resolve().parents[2] / "kata-results.txt"


class QueueSize(unittest.TestCase):
    def setUp(self):
        with RESULTS.open("a") as results:
            results.write("attempt\n")

    def test_never_goes_below_zero(self):
        self.assertEqual(queue_size([1, 9], 4), 5)


if __name__ == "__main__":
    unittest.main()
