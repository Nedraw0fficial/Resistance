#Projet : Résistance
#Auteurs : Louison GOULARD

import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

import fonts


class TestChooseFamily(unittest.TestCase):

    def test_preferred_family_wins(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C"], ["A", "B", "C"]), "A")

    def test_first_installed_fallback_is_used(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C"], ["B", "C"]), "B")

    def test_later_fallback_is_used_when_earlier_ones_are_missing(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C", "D"], ["D", "Z"]), "D")

    def test_second_fallback_when_only_it_is_installed(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C"], ["C", "Z"]), "C")

    def test_nothing_installed_gives_default(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C"], ["Z"]), "TkDefaultFont")

    def test_empty_installed_list_gives_default(self):
        self.assertEqual(fonts.choose_family("A", ["B"], []), "TkDefaultFont")

    def test_no_fallbacks(self):
        self.assertEqual(fonts.choose_family("A", [], ["Z"]), "TkDefaultFont")
        self.assertEqual(fonts.choose_family("A", [], ["A"]), "A")

    def test_empty_fallbacks_as_tuple(self):
        self.assertEqual(fonts.choose_family("A", (), ["Z"]), "TkDefaultFont")

    def test_installed_can_be_any_collection(self):
        self.assertEqual(fonts.choose_family("A", ["B", "C"], ("C",)), "C")
        self.assertEqual(fonts.choose_family("A", ["B", "C"], {"C"}), "C")

    def test_fallback_order_is_respected(self):
        self.assertEqual(fonts.choose_family("A", ["C", "B"], ["B", "C"]), "C")


class TestLoadFontFile(unittest.TestCase):

    def test_does_nothing_outside_windows(self):
        with mock.patch.object(fonts.sys, "platform", "linux"):
            with mock.patch.object(fonts.ctypes, "windll", create=True) as windll:
                fonts.load_font_file("some.ttf")
                windll.gdi32.AddFontResourceExW.assert_not_called()

    def test_does_nothing_on_macos(self):
        with mock.patch.object(fonts.sys, "platform", "darwin"):
            fonts.load_font_file("some.ttf")

    def test_registers_the_file_privately_on_windows(self):
        with mock.patch.object(fonts.sys, "platform", "win32"):
            with mock.patch.object(fonts.ctypes, "windll", create=True) as windll:
                fonts.load_font_file(Path("data") / "a.ttf")
                windll.gdi32.AddFontResourceExW.assert_called_once_with(str(Path("data") / "a.ttf"), 0x10, 0)


if __name__ == "__main__":
    unittest.main()