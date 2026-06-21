"""Unit tests for the grading pipeline."""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock


# ── Deterministic grader tests ─────────────────────────────────────────────

@pytest.mark.asyncio
async def test_deterministic_all_pass():
    test_cases = [
        {"id": "tc1", "input_data": "2 3", "expected_output": "5", "points": 2, "is_hidden": False},
        {"id": "tc2", "input_data": "0 0", "expected_output": "0", "points": 2, "is_hidden": False},
    ]
    mock_results = [
        {"test_case_id": "tc1", "passed": True, "output": "5", "expected": "5", "points_earned": 2},
        {"test_case_id": "tc2", "passed": True, "output": "0", "expected": "0", "points_earned": 2},
    ]
    with patch("app.services.grading.deterministic.run_test_cases", new_callable=AsyncMock, return_value=mock_results):
        from app.services.grading.deterministic import grade_deterministic
        result = await grade_deterministic("print(2+3)", "python", test_cases)

    assert result["total_earned"] == 4
    assert result["total_possible"] == 4
    assert result["score_ratio"] == 1.0
    assert result["all_passed"] is True


@pytest.mark.asyncio
async def test_deterministic_partial_pass():
    test_cases = [
        {"id": "tc1", "input_data": "", "expected_output": "hello", "points": 5, "is_hidden": False},
        {"id": "tc2", "input_data": "", "expected_output": "world", "points": 5, "is_hidden": False},
    ]
    mock_results = [
        {"test_case_id": "tc1", "passed": True, "output": "hello", "expected": "hello", "points_earned": 5},
        {"test_case_id": "tc2", "passed": False, "output": "oops", "expected": "world", "points_earned": 0},
    ]
    with patch("app.services.grading.deterministic.run_test_cases", new_callable=AsyncMock, return_value=mock_results):
        from app.services.grading.deterministic import grade_deterministic
        result = await grade_deterministic("print('hello')", "python", test_cases)

    assert result["total_earned"] == 5
    assert result["score_ratio"] == 0.5
    assert result["all_passed"] is False


# ── AI scorer tests ────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_ai_scorer_returns_zero_when_disabled():
    """When no API key is set, AI scorer returns a zeroed result gracefully."""
    with patch("app.services.grading.ai_scorer.settings") as mock_settings:
        mock_settings.openai_api_key = None
        mock_settings.feature_ai_grading_enabled = False
        from app.services.grading.ai_scorer import grade_with_ai
        result = await grade_with_ai(
            code="print('hello')",
            language="python",
            question_body="Print hello",
            rubric_criteria=[{"id": "c1", "name": "Output", "description": "...", "max_points": 5, "ai_hint": None}],
            deterministic_summary="1/1 tests passed",
        )
    assert result["score_ratio"] == 0.0
    assert result["confidence"] == 1.0  # fully confident that 0 points are awarded when AI grading is disabled
