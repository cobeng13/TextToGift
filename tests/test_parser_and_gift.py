from pathlib import Path

from txt2gift.gift import escape_gift_text, format_question, format_questions, format_stem
from txt2gift.parser import Question, parse_questions


FIXTURE = Path("tests/fixtures/Questions for LMS.txt")


def test_sample_file_parses_expected_count() -> None:
    text = FIXTURE.read_text(encoding="utf-8")
    questions, issues = parse_questions(text)

    assert len(questions) == 4
    assert issues == []


def test_wrapped_choice_lines_are_joined() -> None:
    text = FIXTURE.read_text(encoding="utf-8")
    questions, _ = parse_questions(text)

    q2 = questions[1]
    assert q2.answer == "B"
    assert "adjust teaching." in q2.choices["B"]
    assert "\n" not in q2.choices["B"]


def test_stems_preserve_bullets_and_blank_lines() -> None:
    text = FIXTURE.read_text(encoding="utf-8")
    questions, _ = parse_questions(text)

    q3 = questions[2]
    assert "• Fractions" in q3.stem
    assert "\n\n• Equivalent" in q3.stem


def test_escape_gift_control_characters() -> None:
    raw = "Symbols: ~ = # { } :"
    escaped = escape_gift_text(raw)

    assert escaped == "Symbols\\: \\~ \\= \\# \\{ \\} \\:"


def test_formatted_question_escapes_stem_and_choices() -> None:
    q = Question(
        source_number=1,
        source_line=1,
        stem="Check symbols {A:B} ~ = #",
        choices={"A": "Use {literal} symbols: ~ = #", "B": "Wrong"},
        answer="A",
    )
    rendered = format_question(q, index=1, output_mode="html", title_mode=True)

    assert rendered.startswith("::Q1:: [html]")
    assert "\\{" in rendered and "\\~" in rendered and "\\=" in rendered and "\\#" in rendered and "\\:" in rendered


def test_plain_mode_uses_newline_escape() -> None:
    stem = "Line 1\nLine 2"
    rendered = format_stem(stem, output_mode="plain")

    assert rendered == "Line 1\\nLine 2"


def test_format_questions_joins_with_blank_lines() -> None:
    text = FIXTURE.read_text(encoding="utf-8")
    questions, _ = parse_questions(text)
    rendered = format_questions(questions)

    assert rendered.count("\n\n") == len(questions) - 1


def test_header_with_inline_stem_is_supported() -> None:
    text = """1. Inline stem on header
A. One
B. Two
Answer: B
"""
    questions, issues = parse_questions(text)

    assert issues == []
    assert len(questions) == 1
    assert questions[0].stem == "Inline stem on header"
