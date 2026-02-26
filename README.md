# TXT to GIFT Converter

Small Python 3 desktop app (Tkinter) that converts teacher-authored `.txt` question banks into Moodle **GIFT** multiple-choice format (single correct answer).

## Features

- Parses question banks with this structure:
  - Question header line: `1.` (tolerates extra spaces)
  - Multi-line stem (supports bullets, punctuation, blank lines)
  - Choices on labeled lines: `A.`, `B.`, `C.`, `D.`
  - Wrapped choice lines are merged into the previous choice
  - Answer line: `Answer: B` (case-insensitive, optional trailing period)
- Strict mode:
  - Off: skips malformed questions and logs warnings
  - On: stops at first parse error
- Output options:
  - `HTML (recommended)`: prefix stem with `[html]`, convert newlines to `<br>`
  - `Plain`: convert newlines to `\n`
- Optional GIFT titles: `::Q1::`
- Escapes GIFT control characters in stem/choices: `~ = # { } :`

## Project Structure

- `txt2gift/parser.py` parsing and validation logic (no GUI)
- `txt2gift/gift.py` GIFT escaping and formatting helpers
- `txt2gift/app.py` Tkinter GUI
- `txt2gift/__main__.py` app entrypoint
- `tests/` pytest coverage (headless, no Tkinter tests)
- `examples/` sample input + generated output
- `build_windows.ps1` PyInstaller build helper

## Run Locally

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -U pip pytest
python -m pytest -q
python -m txt2gift
```

## PyInstaller Packaging (Windows)

### One-file EXE (portable, slower startup)

```powershell
pyinstaller --noconsole --onefile -n txt2gift txt2gift/__main__.py
```

### One-dir EXE (recommended for faster startup)

```powershell
pyinstaller --noconsole -n txt2gift txt2gift/__main__.py
```

### With icon

```powershell
pyinstaller --noconsole --onefile -n txt2gift --icon .\assets\app.ico txt2gift/__main__.py
```

### Build helper script

```powershell
./build_windows.ps1 -BuildType onefile
./build_windows.ps1 -BuildType onedir
./build_windows.ps1 -BuildType onefile -IconPath .\assets\app.ico
```

## Optional Installer (Inno Setup)

PyInstaller creates the distributable executable. If you need a traditional Windows installer:

1. Install Inno Setup.
2. Point installer source to:
   - `dist\txt2gift.exe` for onefile, or
   - `dist\txt2gift\` for onedir.
3. Configure app name/version and output installer filename.

Core functionality does **not** depend on Inno Setup.

## Notes on GIFT Syntax

This app writes single-answer multiple-choice questions in standard form:

```text
Question text
{=Correct ~Wrong1 ~Wrong2 ~Wrong3}
```

It escapes control characters in literal text using backslash, per Moodle GIFT rules.

Reference: https://docs.moodle.org/en/GIFT_format

## Example Conversion

- Input sample: `examples/Questions for LMS.txt`
- Output sample: `examples/Questions for LMS.gift`

If you have your own source file (for example `/mnt/data/Questions for LMS.txt`), select it in the GUI and convert directly.
