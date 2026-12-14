import unittest
from analyzer.pattern_detector import detect_patterns


class PatternTests(unittest.TestCase):
    def test_repetition(self):
        self.assertIn("Repetition", detect_patterns("abcabcabcabc"))

    def test_sequences(self):
        for value in ("123", "321", "qwe", "ewq"):
            self.assertIn("Sequential or keyboard pattern", detect_patterns(value))

    def test_year(self):
        self.assertIn("Year-like pattern", detect_patterns("hello2025"))

    def test_random_example(self):
        self.assertEqual(detect_patterns("gV8!hZ2#sL7@wK6?"), [])
