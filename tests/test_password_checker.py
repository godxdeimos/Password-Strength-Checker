import unittest
from analyzer.password_checker import analyze_password


class PasswordTests(unittest.TestCase):
    def test_classifications(self):
        for value, expected in [["123456","Weak"],["password","Weak"],["admin123","Weak"],["A!9x","Weak"],["aaaaaaaaaaaaaaaaaaaa","Weak"],["gV8!hZ2#sL7@wK6?","Strong"],["Hello@123","Weak"],["gV8!hZ2#sL","Medium"]]:
            with self.subTest(value=value):
                self.assertEqual(analyze_password(value)["strength"], expected)

    def test_validation(self):
        for value in ("", "a"*129, None):
            with self.assertRaises(ValueError):
                analyze_password(value)

    def test_unicode(self):
        self.assertEqual(analyze_password("你好 🌍 café")["length"], 9)
        self.assertFalse(analyze_password("   ")["types"]["special"])

    def test_character_types(self):
        self.assertTrue(all(analyze_password("Hello@123")["types"].values()))

    def test_case_insensitive_blocklist(self):
        self.assertTrue(analyze_password("PASSWORD")["common"])
