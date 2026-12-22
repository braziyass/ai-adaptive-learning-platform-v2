import pytest

from app.application.services.leveling import LevelingService


@pytest.mark.parametrize("score, expected", [(None, False), (0, False), (79, False), (80, True), (100, True)])
def test_validation_pass_threshold(score, expected):
    assert LevelingService.is_validation_pass(score) is expected


@pytest.mark.parametrize("gradable, total, expected", [(0, 0, False), (0, 5, False), (3, 5, False), (4, 5, True), (5, 5, True)])
def test_a_test_that_cannot_reach_the_threshold_is_not_required(gradable, total, expected):
    assert LevelingService.is_passable(gradable, total) is expected
