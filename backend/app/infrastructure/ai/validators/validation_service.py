from __future__ import annotations

from typing import Any


def _match_answer(answer: Any, options: list[str]) -> str | None:
    """Return the option designated by the model's answer, or None if unclear."""
    if isinstance(answer, bool):
        answer = "vrai" if answer else "faux"
    text = str(answer if answer is not None else "").strip()
    if not text:
        return None
    if not options:
        return text

    by_text = {option.lower(): option for option in options}
    if text.lower() in by_text:
        return by_text[text.lower()]
    translated = {"true": "vrai", "false": "faux", "vrai": "true", "faux": "false"}.get(text.lower())
    if translated in by_text:
        return by_text[translated]
    # "B" designates the second option.
    if len(text) == 1 and text.isalpha():
        position = ord(text.lower()) - ord("a")
        if 0 <= position < len(options):
            return options[position]
    return None


def gradable_questions(questions: Any) -> list[dict[str, Any]]:
    """Keep the questions a student can actually get right.

    Grading compares the submitted text with the stored answer: a question
    without an answer, or whose answer is not one of its options, would count
    as wrong for everybody.
    """
    if not isinstance(questions, list):
        return []
    result: list[dict[str, Any]] = []
    for item in questions:
        if not isinstance(item, dict) or not str(item.get("question") or "").strip():
            continue
        raw_options = item.get("options")
        options = [str(option).strip() for option in raw_options if str(option).strip()] if isinstance(raw_options, list) else []
        answer = _match_answer(item.get("answer"), options)
        if answer is not None:
            result.append({**item, "options": options, "answer": answer})
    return result


class ValidationService:
    def ensure_non_empty_chunks(self, chunks: list[dict[str, Any]] | list[Any]) -> None:
        if not chunks:
            raise ValueError("RAG retrieval returned no chunks")

    def validate_lesson_payload(self, payload: dict[str, Any]) -> None:
        if not payload.get("title") or not payload.get("content"):
            raise ValueError("Lesson payload is missing title or content")

    def validate_quiz_payload(self, payload: dict[str, Any]) -> None:
        questions = payload.get("questions")
        if not payload.get("title") or not isinstance(questions, list) or not questions:
            raise ValueError("Quiz payload is invalid")
        self._keep_gradable_questions(payload)

    def validate_assessment_payload(self, payload: dict[str, Any]) -> None:
        questions = payload.get("questions")
        if not payload.get("title") or not isinstance(questions, list) or not questions:
            raise ValueError("Assessment payload is invalid")
        self._keep_gradable_questions(payload)

    def _keep_gradable_questions(self, payload: dict[str, Any]) -> None:
        questions = gradable_questions(payload["questions"])
        if not questions:
            raise ValueError("No question has a usable answer")
        payload["questions"] = questions
