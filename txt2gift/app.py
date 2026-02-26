from __future__ import annotations

import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .gift import format_questions
from .parser import ParseError, parse_questions


class TxtToGiftApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("TXT to GIFT Converter")
        self.root.minsize(780, 480)

        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.output_mode_var = tk.StringVar(value="html")
        self.title_mode_var = tk.BooleanVar(value=False)
        self.strict_mode_var = tk.BooleanVar(value=False)

        self._build_ui()
        self._wire_events()
        self._update_convert_state()

    def _build_ui(self) -> None:
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(4, weight=1)

        ttk.Label(self.root, text="Input file").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.input_entry = ttk.Entry(self.root, textvariable=self.input_var, state="readonly")
        self.input_entry.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        ttk.Button(self.root, text="Browse...", command=self._browse_input).grid(row=0, column=2, padx=8, pady=8)

        ttk.Label(self.root, text="Output file").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        self.output_entry = ttk.Entry(self.root, textvariable=self.output_var)
        self.output_entry.grid(row=1, column=1, padx=8, pady=8, sticky="ew")
        ttk.Button(self.root, text="Save as...", command=self._browse_output).grid(row=1, column=2, padx=8, pady=8)

        options_frame = ttk.LabelFrame(self.root, text="Options")
        options_frame.grid(row=2, column=0, columnspan=3, padx=8, pady=8, sticky="ew")
        options_frame.columnconfigure(0, weight=1)

        format_frame = ttk.Frame(options_frame)
        format_frame.grid(row=0, column=0, padx=8, pady=6, sticky="w")
        ttk.Label(format_frame, text="Output format:").pack(side="left", padx=(0, 8))
        ttk.Radiobutton(
            format_frame,
            text="HTML (recommended)",
            variable=self.output_mode_var,
            value="html",
        ).pack(side="left", padx=(0, 8))
        ttk.Radiobutton(
            format_frame,
            text="Plain",
            variable=self.output_mode_var,
            value="plain",
        ).pack(side="left")

        checks_frame = ttk.Frame(options_frame)
        checks_frame.grid(row=1, column=0, padx=8, pady=(0, 6), sticky="w")
        ttk.Checkbutton(checks_frame, text="Add question names (::Q1::)", variable=self.title_mode_var).pack(
            side="left", padx=(0, 18)
        )
        ttk.Checkbutton(checks_frame, text="Strict (stop on first error)", variable=self.strict_mode_var).pack(
            side="left"
        )

        button_frame = ttk.Frame(self.root)
        button_frame.grid(row=3, column=0, columnspan=3, padx=8, pady=(0, 8), sticky="ew")
        button_frame.columnconfigure(2, weight=1)

        self.convert_button = ttk.Button(button_frame, text="Convert", command=self._convert)
        self.convert_button.grid(row=0, column=0, padx=(0, 8))
        ttk.Button(button_frame, text="Open output folder", command=self._open_output_folder).grid(row=0, column=1)

        ttk.Label(self.root, text="Log").grid(row=4, column=0, padx=8, sticky="nw")
        self.log_text = tk.Text(self.root, height=14, wrap="word")
        self.log_text.grid(row=4, column=1, columnspan=2, padx=8, pady=(0, 8), sticky="nsew")

    def _wire_events(self) -> None:
        self.input_var.trace_add("write", lambda *_: self._update_convert_state())
        self.output_var.trace_add("write", lambda *_: self._update_convert_state())

    def _update_convert_state(self) -> None:
        can_convert = bool(self.input_var.get().strip()) and bool(self.output_var.get().strip())
        self.convert_button.configure(state=("normal" if can_convert else "disabled"))

    def _browse_input(self) -> None:
        path = filedialog.askopenfilename(
            title="Select input text file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not path:
            return
        self.input_var.set(path)
        if not self.output_var.get().strip():
            suggested = str(Path(path).with_suffix(".gift"))
            self.output_var.set(suggested)

    def _browse_output(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Select output file",
            defaultextension=".gift",
            filetypes=[("GIFT files", "*.gift"), ("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            self.output_var.set(path)

    def _log(self, message: str) -> None:
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")

    def _clear_log(self) -> None:
        self.log_text.delete("1.0", "end")

    def _convert(self) -> None:
        self._clear_log()

        input_path = Path(self.input_var.get())
        output_path = Path(self.output_var.get())
        self._log(f"Reading input: {input_path}")

        try:
            text = input_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = input_path.read_text(encoding="utf-8-sig")
        except Exception as exc:
            messagebox.showerror("Conversion failed", f"Could not read input file:\n{exc}")
            self._log(f"ERROR: {exc}")
            return

        strict = self.strict_mode_var.get()
        try:
            questions, issues = parse_questions(text, strict=strict)
        except ParseError as exc:
            issue = exc.issue
            self._log(
                f"ERROR: Q{issue.question_number if issue.question_number is not None else '?'} "
                f"(line {issue.line}) - {issue.message}"
            )
            messagebox.showerror("Conversion failed", str(exc))
            return

        for issue in issues:
            q_label = f"Q{issue.question_number}" if issue.question_number is not None else "Q?"
            self._log(f"WARN: {q_label} (line {issue.line}) - {issue.message}")

        if not questions:
            messagebox.showerror("Conversion failed", "No valid questions were found.")
            self._log("ERROR: No valid questions parsed.")
            return

        output_mode = self.output_mode_var.get()
        title_mode = self.title_mode_var.get()
        rendered = format_questions(questions, output_mode=output_mode, title_mode=title_mode)

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(rendered, encoding="utf-8")
        except Exception as exc:
            messagebox.showerror("Conversion failed", f"Could not write output file:\n{exc}")
            self._log(f"ERROR: {exc}")
            return

        skipped = len(issues)
        summary = (
            f"Converted {len(questions)} questions. Skipped {skipped} (malformed). "
            f"Output: {output_path}"
        )
        self._log(summary)
        messagebox.showinfo("Conversion complete", summary)

    def _open_output_folder(self) -> None:
        output = self.output_var.get().strip()
        if not output:
            messagebox.showinfo("Open output folder", "Set an output file first.")
            return

        path = Path(output)
        folder = path.parent if path.parent.exists() else Path.cwd()

        try:
            if os.name == "nt":
                os.startfile(folder)  # type: ignore[attr-defined]
            else:
                messagebox.showinfo("Open output folder", str(folder))
        except Exception as exc:
            messagebox.showerror("Open output folder", f"Could not open folder:\n{exc}")


def run() -> None:
    root = tk.Tk()
    TxtToGiftApp(root)
    root.mainloop()
