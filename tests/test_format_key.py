import unittest
from keystroke_awareness import format_key


class FakeKey:
    def __init__(self, value, char_marker=False):
        self.value = value
        if char_marker:
            self.char = value

    def __str__(self):
        return self.value


class FormatKeyTests(unittest.TestCase):
    def test_printable_character(self):
        key = FakeKey("a", char_marker=True)
        self.assertEqual(format_key(key), "a")

    def test_enter_key(self):
        key = FakeKey("Key.enter")
        self.assertEqual(format_key(key), "[ENTER]")

    def test_function_key(self):
        key = FakeKey("Key.f5")
        self.assertEqual(format_key(key), "[F5]")


if __name__ == "__main__":
    unittest.main()
