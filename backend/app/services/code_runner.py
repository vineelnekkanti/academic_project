import asyncio
import httpx
from app.config import get_settings
from app.core.exceptions import ServiceUnavailableError, GradingError

settings = get_settings()

RUNNER_URLS = {
    "python": settings.python_runner_url,
    "r": settings.r_runner_url,
}


async def run_code(
    code: str,
    language: str,
    stdin: str | None = None,
    timeout: int | None = None,
) -> dict:
    """
    Sends code to the sandboxed runner and returns:
    {
        "stdout": str,
        "stderr": str,
        "exit_code": int,
        "duration_ms": int
    }
    """
    runner_url = RUNNER_URLS.get(language.lower())
    if not runner_url:
        raise GradingError(f"No code runner available for language: {language}")

    payload = {
        "code": code,
        "stdin": stdin or "",
        "timeout": timeout or settings.sandbox_timeout_seconds,
    }

    try:
        async with httpx.AsyncClient(timeout=settings.sandbox_timeout_seconds + 5) as client:
            response = await client.post(f"{runner_url}/run", json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise GradingError(f"Runner returned error: {exc.response.status_code}")
    except httpx.RequestError:
        raise ServiceUnavailableError(f"{language} code runner is unavailable")


async def run_test_cases(
    code: str,
    language: str,
    test_cases: list[dict],
) -> list[dict]:
    """
    Runs each test case sequentially and returns results.
    Each test_case dict: {id, input_data, expected_output, points, is_hidden}
    Returns: [{id, passed, output, expected, points_earned}]
    """
    results = []
    for tc in test_cases:
        try:
            result = await run_code(
                code=code,
                language=language,
                stdin=tc.get("input_data") or "",
            )
            stdout = (result.get("stdout") or "").strip()
            expected = (tc.get("expected_output") or "").strip()
            passed = stdout == expected and result.get("exit_code", 1) == 0
            results.append({
                "test_case_id": str(tc["id"]),
                "passed": passed,
                "output": stdout if not tc.get("is_hidden") else "[hidden]",
                "expected": expected if not tc.get("is_hidden") else "[hidden]",
                "points_earned": tc["points"] if passed else 0.0,
                "error": result.get("stderr", "") if not tc.get("is_hidden") else None,
            })
        except (GradingError, ServiceUnavailableError) as exc:
            results.append({
                "test_case_id": str(tc["id"]),
                "passed": False,
                "output": None,
                "expected": None,
                "points_earned": 0.0,
                "error": str(exc),
            })
    return results
