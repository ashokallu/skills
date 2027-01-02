import unittest

from exercises.pairs import has_pair


class HasPair(unittest.TestCase):
    def test_finds_a_pair(self):
        self.assertTrue(has_pair([20, 55, 40, 70], 90))

    def test_does_not_use_one_entry_twice(self):
        self.assertFalse(has_pair([45, 20], 90))

    def test_two_equal_entries_are_a_pair(self):
        self.assertTrue(has_pair([45, 45], 90))


if __name__ == "__main__":
    unittest.main()
