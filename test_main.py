import os
import stat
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


    def test_partial_save_preserves_previous_file(self):
        def broken_lines():
            yield "first line"
            raise OSError("simulated write failure")

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.txt"
            output.write_bytes(b"previous contents")
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo") as info, \
                 patch("main.messagebox.showerror") as error:
                main.save_processed_lines(broken_lines())
                error.assert_called_once()
                info.assert_not_called()
            self.assertEqual(output.read_bytes(), b"previous contents")
            self.assertEqual(list(Path(directory).iterdir()), [output])

    def test_partial_save_does_not_create_new_output(self):
        def broken_lines():
            yield "first line"
            raise OSError("simulated write failure")

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.txt"
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo") as info, \
                 patch("main.messagebox.showerror") as error:
                main.save_processed_lines(broken_lines())
                error.assert_called_once()
                info.assert_not_called()
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_replace_failure_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.txt"
            output.write_bytes(b"previous contents")
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("os.replace", side_effect=PermissionError("locked")), \
                 patch("main.messagebox.showinfo") as info, \
                 patch("main.messagebox.showerror") as error:
                main.save_processed_lines(["new contents"])
                error.assert_called_once()
                info.assert_not_called()
            self.assertEqual(output.read_bytes(), b"previous contents")
            self.assertEqual(list(Path(directory).iterdir()), [output])

    def test_successful_overwrite_and_empty_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.txt"
            output.write_bytes(b"previous contents")
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo") as info:
                main.save_processed_lines(["Příbram"])
                self.assertEqual(output.read_text(encoding="utf-8"), "Příbram\n")
                main.save_processed_lines([])
                self.assertEqual(output.read_bytes(), b"")
                self.assertEqual(info.call_count, 2)
            self.assertEqual(list(Path(directory).iterdir()), [output])


    @unittest.skipUnless(os.name == "posix", "POSIX mode bits")
    def test_existing_mode_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out.txt"
            output.write_bytes(b"old")
            output.chmod(0o640)
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo"):
                main.save_processed_lines(["new"])
            self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o640)

    @unittest.skipUnless(os.name == "posix", "POSIX symlink fixture")
    def test_symlink_not_replaced_or_truncated(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target.txt"
            target.write_bytes(b"old")
            output = Path(directory) / "out.txt"
            output.symlink_to(target)
            with patch("main.filedialog.asksaveasfilename", return_value=str(output)), \
                 patch("main.messagebox.showinfo") as info, \
                 patch("main.messagebox.showerror") as error:
                main.save_processed_lines(["new"])
                error.assert_called_once()
                info.assert_not_called()
            self.assertTrue(output.is_symlink())
            self.assertEqual(target.read_bytes(), b"old")

if __name__ == "__main__":
    unittest.main()
