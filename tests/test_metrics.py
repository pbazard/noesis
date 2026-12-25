import unittest

from noesis_asr.metrics import wer


class TestWordErrorRate(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(wer("It's good!", "it’s GOOD"), 0)

    def test_substitution_and_deletion(self):
        self.assertEqual(wer("the cat sat on the mat", "the dog sat on mat"), 2/6)

    def test_insertions(self):
        self.assertEqual(wer("hello", "hello there again"), 2)

    def test_empty_reference(self):
        with self.assertRaises(ValueError):
            wer("", "hello")
