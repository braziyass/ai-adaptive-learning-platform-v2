import pytest

from app.infrastructure.ai.workers.worker import normalize_question_type


@pytest.mark.parametrize(
    ("raw_type", "options", "expected"),
    [
        ("multiple_choice", ["a", "b"], "multiple_choice"),
        ("single_choice", ["a", "b"], "multiple_choice"),
        ("QCM", ["a", "b"], "multiple_choice"),
        (None, ["a", "b"], "multiple_choice"),
        ("True/False", [], "true_false"),
        ("vrai ou faux", [], "true_false"),
        ("short-answer", [], "short_answer"),
        ("open", None, "short_answer"),
    ],
)
def test_normalize_question_type(raw_type, options, expected):
    assert normalize_question_type(raw_type, options) == expected
