from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Dict, List, Tuple

QUESTION_HEADER_RE = re.compile(r"^\s*(\d+)\.\s*(.*?)\s*$")
CHOICE_RE = re.compile(r"^\s*([A-Da-d])\.\s*(.*)$")
ANSWER_RE = re.compile(r"^\s*answer\s*:\s*([A-Da-d])\.?\s*$", re.IGNORECASE)


@dataclass(frozen=True)
class Question:
    source_number: int
    source_line: int
    stem: str
    choices: Dict[str, str]
    answer: str


@dataclass(frozen=True)
class ParseIssue:
    message: str
    line: int
    question_number: int | None = None


class ParseError(Exception):
    def __init__(self, issue: ParseIssue):
        self.issue = issue
        super().__init__(f"Line {issue.line}: {issue.message}")


def _is_question_header(line: str) -> re.Match[str] | None:
    return QUESTION_HEADER_RE.match(line)


def parse_questions(text: str, strict: bool = False) -> Tuple[List[Question], List[ParseIssue]]:
    lines = text.lstrip("\ufeff").splitlines()
    questions: List[Question] = []
    issues: List[ParseIssue] = []

    i = 0
    while i < len(lines):
        header = _is_question_header(lines[i])
        if not header:
            i += 1
            continue

        source_number = int(header.group(1))
        source_line = i + 1
        inline_stem = header.group(2).strip()
        i += 1

        stem_lines: List[str] = [inline_stem] if inline_stem else []
        while i < len(lines) and not CHOICE_RE.match(lines[i]):
            if _is_question_header(lines[i]):
                issue = ParseIssue(
                    message="Missing choices/answer before next question header",
                    line=i + 1,
                    question_number=source_number,
                )
                if strict:
                    raise ParseError(issue)
                issues.append(issue)
                break
            stem_lines.append(lines[i])
            i += 1
        else:
            pass

        if i >= len(lines) or not CHOICE_RE.match(lines[i]):
            if not (issues and issues[-1].question_number == source_number and "Missing choices/answer" in issues[-1].message):
                issue = ParseIssue(
                    message="No choices found for question",
                    line=source_line,
                    question_number=source_number,
                )
                if strict:
                    raise ParseError(issue)
                issues.append(issue)
            continue

        choices: Dict[str, str] = {}
        answer_letter: str | None = None
        malformed = False

        while i < len(lines):
            answer_match = ANSWER_RE.match(lines[i])
            if answer_match:
                answer_letter = answer_match.group(1).upper()
                i += 1
                break

            choice_match = CHOICE_RE.match(lines[i])
            if not choice_match:
                if _is_question_header(lines[i]):
                    issue = ParseIssue(
                        message="Missing answer line before next question header",
                        line=i + 1,
                        question_number=source_number,
                    )
                else:
                    issue = ParseIssue(
                        message="Expected choice label (A.-D.) or Answer: X",
                        line=i + 1,
                        question_number=source_number,
                    )
                if strict:
                    raise ParseError(issue)
                issues.append(issue)
                malformed = True
                break

            label = choice_match.group(1).upper()
            if label in choices:
                issue = ParseIssue(
                    message=f"Duplicate choice label '{label}'",
                    line=i + 1,
                    question_number=source_number,
                )
                if strict:
                    raise ParseError(issue)
                issues.append(issue)
                malformed = True
                break

            choice_lines = [choice_match.group(2).rstrip()]
            i += 1
            while i < len(lines):
                if CHOICE_RE.match(lines[i]) or ANSWER_RE.match(lines[i]) or _is_question_header(lines[i]):
                    break
                choice_lines.append(lines[i].rstrip())
                i += 1

            choices[label] = _normalize_choice_text(choice_lines)

        if malformed:
            while i < len(lines) and not _is_question_header(lines[i]):
                i += 1
            continue

        if answer_letter is None:
            issue = ParseIssue(
                message="Missing answer line",
                line=i + 1 if i < len(lines) else source_line,
                question_number=source_number,
            )
            if strict:
                raise ParseError(issue)
            issues.append(issue)
            while i < len(lines) and not _is_question_header(lines[i]):
                i += 1
            continue

        if answer_letter not in choices:
            issue = ParseIssue(
                message=f"Answer '{answer_letter}' does not match available choices",
                line=i,
                question_number=source_number,
            )
            if strict:
                raise ParseError(issue)
            issues.append(issue)
            continue

        if len(choices) < 2:
            issue = ParseIssue(
                message="At least two choices are required",
                line=source_line,
                question_number=source_number,
            )
            if strict:
                raise ParseError(issue)
            issues.append(issue)
            continue

        stem = "\n".join(_rstrip_trailing_blank_lines(stem_lines)).strip("\n")
        if not stem:
            issue = ParseIssue(
                message="Question stem is empty",
                line=source_line,
                question_number=source_number,
            )
            if strict:
                raise ParseError(issue)
            issues.append(issue)
            continue

        questions.append(
            Question(
                source_number=source_number,
                source_line=source_line,
                stem=stem,
                choices=choices,
                answer=answer_letter,
            )
        )

    return questions, issues


def _normalize_choice_text(lines: List[str]) -> str:
    parts = [segment.strip() for segment in lines if segment.strip()]
    return " ".join(parts)


def _rstrip_trailing_blank_lines(lines: List[str]) -> List[str]:
    trimmed = list(lines)
    while trimmed and not trimmed[-1].strip():
        trimmed.pop()
    return trimmed
