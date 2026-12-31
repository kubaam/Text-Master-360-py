import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from main import read_files, remove_duplicate_lines, filter_lines, clean_lines

class TextProcessingTests(unittest.TestCase):
    def test_merge_utf8_bom_and_plain_files(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "bom.txt").write_text("Příbram\npear\n", encoding="utf-8-sig")
            (p / "plain.txt").write_text("Příbram\napple\n", encoding="utf-8")
            lines = read_files([p / "bom.txt", p / "plain.txt"])
            self.assertEqual(lines, ["Příbram", "pear", "Příbram", "apple"])
            self.assertEqual(remove_duplicate_lines(lines), ["Příbram", "pear", "apple"])

    def test_filter_unicode_casefold(self):
        self.assertEqual(filter_lines(["Straße", "STRASSE", "other"], ["strasse"]), ["other"])

    def test_filter_substrings_and_blank(self):
        self.assertEqual(filter_lines(["Category", "other"], ["cat"]), ["other"])
        self.assertEqual(filter_lines(["x"], []), ["x"])

    def test_dedup_words_keeps_case_punctuation(self):
        self.assertEqual(clean_lines(["A A a pie pie, pie"]), ["A a pie pie,"])

    def test_duplicate_line_button_saves_bom_free_result(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "a.txt").write_text("Příbram\npear\n", encoding="utf-8-sig")
            (p / "b.txt").write_text("Příbram\napple\n", encoding="utf-8")
            output = p / "out.txt"
            with patch.object(main, "selected_files", [p / "a.txt", p / "b.txt"]), \
                 patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo") as info:
                main.process_remove_duplicate_lines()
                info.assert_called_once()
            self.assertEqual(output.read_text(encoding="utf-8"), "Příbram\npear\napple\n")
            self.assertTrue((p / "a.txt").read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_filter_button_saves_unicode_result(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "input.txt").write_text("Straße\nother\n", encoding="utf-8")
            output = p / "out.txt"
            with patch.object(main, "selected_files", [p / "input.txt"]), \
                 patch("main.filter_entry", create=True) as entry, \
                 patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo"):
                entry.get.return_value = "strasse"
                main.process_filter_lines()
            self.assertEqual(output.read_text(encoding="utf-8"), "other\n")

    def test_invalid_encoding_still_reports_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.txt"
            path.write_bytes(b"\xff")
            with patch("main.messagebox.showerror") as error:
                self.assertIsNone(read_files([path]))
                error.assert_called_once()

if __name__ == "__main__":
    unittest.main()
