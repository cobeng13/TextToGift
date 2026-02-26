from __future__ import annotations

from html import escape as html_escape

from .parser import Question

_GIFT_CONTROL_CHARS = set("~=#{}:")


def escape_gift_text(text: str) -> str:
    out = []
    for ch in text:
        if ch in _GIFT_CONTROL_CHARS:
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def format_stem(stem: str, output_mode: str) -> str:
    if output_mode == "html":
        html_text = html_escape(stem, quote=False).replace("\n", "<br>")
        return "[html]" + escape_gift_text(html_text)

    if output_mode == "plain":
        return escape_gift_text(stem.replace("\n", "\\n"))

    raise ValueError(f"Unsupported output mode: {output_mode}")


def format_question(question: Question, index: int, output_mode: str = "html", title_mode: bool = False) -> str:
    stem = format_stem(question.stem, output_mode)
    if title_mode:
        stem = f"::Q{index}:: " + stem

    correct = escape_gift_text(question.choices[question.answer])
    wrong_parts = [
        escape_gift_text(text)
        for label, text in sorted(question.choices.items())
        if label != question.answer
    ]

    answer_block = "{" + "=" + correct + " " + " ".join(f"~{text}" for text in wrong_parts) + "}"
    return stem + "\n" + answer_block


def format_questions(questions: list[Question], output_mode: str = "html", title_mode: bool = False) -> str:
    rendered = [
        format_question(question, idx + 1, output_mode=output_mode, title_mode=title_mode)
        for idx, question in enumerate(questions)
    ]
    return "\n\n".join(rendered) + ("\n" if rendered else "")
