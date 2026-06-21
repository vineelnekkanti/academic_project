"""
AI-assisted rubric scoring using OpenAI GPT-4o-mini.

This runs AFTER deterministic grading and scores qualitative rubric dimensions
(code quality, style, approach correctness).
"""
import json
import textwrap

from openai import AsyncOpenAI

from app.config import get_settings
from app.core.exceptions import GradingError

settings = get_settings()
_client: AsyncOpenAI | None = None


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


GRADING_SYSTEM_PROMPT = textwrap.dedent("""
    You are an expert programming instructor grading a student's code submission.
    Your job is to score each rubric criterion honestly and consistently.
    
    Rules:
    - Be objective and fair.
    - Award partial credit where appropriate.
    - Return ONLY valid JSON. No explanation text outside JSON.
    - Never award more points than max_points for any criterion.
    - If the code cannot be evaluated for a criterion, award 0 points.
""").strip()


async def grade_with_ai(
    code: str,
    language: str,
    question_body: str,
    rubric_criteria: list[dict],
    deterministic_summary: str | None = None,
) -> dict:
    """
    Returns:
    {
        "criteria_scores": [{criterion_id, name, earned, max, rationale}],
        "total_earned": float,
        "total_possible": float,
        "score_ratio": float,
        "confidence": float,        # Model self-reported confidence 0-1
        "model_used": str,
    }
    """
    if not settings.feature_ai_grading_enabled or not settings.openai_api_key:
        return _zero_ai_score(rubric_criteria)

    criteria_text = "\n".join(
        f"- {c['name']} (max {c['max_points']} pts): {c['description']}"
        + (f"\n  Grading hint: {c['ai_hint']}" if c.get("ai_hint") else "")
        for c in rubric_criteria
    )

    user_prompt = textwrap.dedent(f"""
        Question: {question_body}
        Language: {language.upper()}
        {f"Deterministic test results: {deterministic_summary}" if deterministic_summary else ""}
        
        Student's code:
        ```{language}
        {code[:3000]}
        ```
        
        Rubric criteria to score:
        {criteria_text}
        
        Respond with JSON only:
        {{
          "criteria_scores": [
            {{"criterion_id": "<id>", "earned": <float>, "max": <float>, "rationale": "<string>"}}
          ],
          "confidence": <float 0.0-1.0>,
          "overall_notes": "<brief summary>"
        }}
    """).strip()

    try:
        client = get_openai_client()
        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": GRADING_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=settings.ai_max_tokens_per_response,
            response_format={"type": "json_object"},
            temperature=0.1,  # Low temp for consistency
        )
        raw = response.choices[0].message.content
        result = json.loads(raw)

        criteria_scores = result.get("criteria_scores", [])
        total_possible = sum(c["max_points"] for c in rubric_criteria)
        total_earned = sum(min(s["earned"], s["max"]) for s in criteria_scores)
        confidence = float(result.get("confidence", 0.7))

        # Attach criterion names from rubric
        id_to_name = {str(c["id"]): c["name"] for c in rubric_criteria}
        for s in criteria_scores:
            s["name"] = id_to_name.get(s.get("criterion_id", ""), "Unknown")

        return {
            "criteria_scores": criteria_scores,
            "total_earned": total_earned,
            "total_possible": total_possible,
            "score_ratio": total_earned / total_possible if total_possible > 0 else 0.0,
            "confidence": confidence,
            "rationale": result.get("overall_notes", ""),
            "model_used": settings.openai_model,
            "tokens_used": response.usage.total_tokens if response.usage else 0,
        }
    except json.JSONDecodeError:
        raise GradingError("AI scorer returned invalid JSON")
    except Exception as exc:
        raise GradingError(f"AI scoring failed: {exc}")


def _zero_ai_score(rubric_criteria: list[dict]) -> dict:
    total_possible = sum(c["max_points"] for c in rubric_criteria)
    return {
        "criteria_scores": [
            {"criterion_id": str(c.get("id", "")), "name": c["name"], "earned": 0.0, "max": c["max_points"], "rationale": "AI grading disabled"}
            for c in rubric_criteria
        ],
        "total_earned": 0.0,
        "total_possible": total_possible,
        "score_ratio": 0.0,
        "confidence": 1.0,
        "rationale": "AI grading disabled",
        "model_used": "none",
        "tokens_used": 0,
    }
