import pytest

from app.infrastructure.ai.prompts.prompt_builder import PromptBuilder
from app.infrastructure.ai.types import GenerationRequest
from app.infrastructure.ai.validators.validation_service import ValidationService, gradable_questions


def _question(answer, options=("Un", "Deux")):
    return {"question": "Q ?", "type": "multiple_choice", "options": list(options), "answer": answer}


@pytest.mark.parametrize(
    ("answer", "options", "expected"),
    [
        ("Deux", ("Un", "Deux"), "Deux"),
        (" deux ", ("Un", "Deux"), "Deux"),
        ("B", ("Un", "Deux"), "Deux"),
        (True, ("Vrai", "Faux"), "Vrai"),
        ("false", ("Vrai", "Faux"), "Faux"),
        ("libre", (), "libre"),
    ],
)
def test_answer_is_matched_to_an_option(answer, options, expected):
    assert gradable_questions([_question(answer, options)])[0]["answer"] == expected


@pytest.mark.parametrize("answer", [None, "", "Trois", "Z"])
def test_question_without_usable_answer_is_dropped(answer):
    assert gradable_questions([_question(answer)]) == []


def test_assessment_without_any_answer_is_rejected():
    payload = {"title": "T", "questions": [{"question": "Q ?", "options": ["Un", "Deux"]}]}
    with pytest.raises(ValueError):
        ValidationService().validate_assessment_payload(payload)


@pytest.mark.parametrize("builder", ["build_quiz_prompt", "build_placement_test_prompt", "build_validation_test_prompt"])
def test_every_assessment_prompt_asks_for_answers(builder):
    prompt = getattr(PromptBuilder(), builder)(GenerationRequest("T", "S", 1), [])
    assert "answer reprend exactement" in prompt
