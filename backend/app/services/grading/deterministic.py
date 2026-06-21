"""
Deterministic test-case grading engine.

This runs first in all grading pipelines and provides the primary score.
"""
from app.services.code_runner import run_test_cases


async def grade_deterministic(
    code: str,
    language: str,
    test_cases: list[dict],
) -> dict:
    """
    Returns:
    {
        "total_earned": float,
        "total_possible": float,
        "score_ratio": float,       # 0.0-1.0
        "test_results": list[dict], # per-test pass/fail details
        "all_passed": bool,
    }
    """
    if not test_cases:
        return {
            "total_earned": 0.0,
            "total_possible": 0.0,
            "score_ratio": 1.0,
            "test_results": [],
            "all_passed": True,
        }

    results = await run_test_cases(code, language, test_cases)
    total_possible = sum(tc["points"] for tc in test_cases)
    total_earned = sum(r["points_earned"] for r in results)
    all_passed = all(r["passed"] for r in results)

    return {
        "total_earned": total_earned,
        "total_possible": total_possible,
        "score_ratio": total_earned / total_possible if total_possible > 0 else 0.0,
        "test_results": results,
        "all_passed": all_passed,
    }
