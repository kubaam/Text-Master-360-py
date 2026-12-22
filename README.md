# Text Master 360

A small Python desktop app for cleaning up `.txt` lists: merge files, remove duplicate lines, drop lines that contain certain words, and remove repeated words.

[![License](https://img.shields.io/github/license/kubaam/Text-Master-360-py)](LICENSE)
[![Stars](https://img.shields.io/github/stars/kubaam/Text-Master-360-py)](https://github.com/kubaam/Text-Master-360-py/stargazers)
[![Issues](https://img.shields.io/github/issues/kubaam/Text-Master-360-py)](https://github.com/kubaam/Text-Master-360-py/issues)

## Quick start

You need Python 3 with `tkinter` (included in the python.org installers; on Debian/Ubuntu run `sudo apt-get install python3-tk`). There are no packages to install.

```bash
git clone https://github.com/kubaam/Text-Master-360-py.git
cd Text-Master-360-py
python main.py
```

## Usage

1. In the **TXT Files** tab, click **Add Files** and pick one or more `.txt` files.
2. Open the tab for the operation you want and click its button.
3. Choose where to save the result.

Your original files stay unchanged unless you choose to save over one of them.

## What each tab does

| Tab | Result |
| --- | --- |
| TXT Files | Lists the selected files. **Clear List** empties the list, not the files. |
| Remove Duplicate Lines | Keeps the first copy of each line, in the original order, across all files |
| Filter Lines by Words | Removes every line that contains any of your comma-separated words |
| Remove Duplicate Words | Keeps the first copy of each word within each line |

Every operation reads all selected files in list order and saves one merged file.

### Example

Input:

```text
apple pie pie
banana split
apple pie pie
Cherry cake
```

| Operation | Output |
| --- | --- |
| Remove Duplicate Lines | `apple pie pie`, `banana split`, `Cherry cake` |
| Filter Lines by Words with `cherry, split` | `apple pie pie`, `apple pie pie` |
| Remove Duplicate Words | `apple pie`, `banana split`, `apple pie`, `Cherry cake` |

## Matching rules

- **Duplicate lines** must match exactly, including capital letters and spaces.
- **Filter words** ignore capital letters and also match inside longer words: `cat` removes a line with `Category`.
- **Duplicate words** are case-sensitive, and attached punctuation counts: `pie` and `pie,` are different words. Runs of spaces and tabs become one space.

## Limits

- Files must be UTF-8. A file in another encoding can stop the operation with an error message.
- Operations do not chain. To apply two, save the first result, clear the list and add the saved file.
- All selected files are loaded into memory, so very large files need enough RAM.
- There is no preview, undo or command line.

## FAQ

**How do I remove duplicate lines from several text files at once?**
Add all of them in the **TXT Files** tab, then use **Remove Duplicate Lines**. You get one merged file without repeats.

**Can I just merge text files?**
Yes. Use **Filter Lines by Words** with the word field empty. All lines are kept.

**Does it upload my files?**
No. The app uses only the Python standard library and makes no network requests.

## Contributing

[Issues](https://github.com/kubaam/Text-Master-360-py/issues) and pull requests are welcome.

If the tool is useful to you, you can support it through [PayPal](https://paypal.me/JakubAmbrus).

## License

[MIT](LICENSE)
