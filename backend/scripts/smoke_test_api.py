import argparse
import sys
from typing import Any

import httpx

PROF_EMAIL = "prof.demo@academicode.local"
PROF_PASSWORD = "ProfDemoPass1!"
STUDENT_EMAIL = "student.demo@academicode.local"
STUDENT_PASSWORD = "StudentDemoPass1!"


def assert_status(response: httpx.Response, expected: int, label: str) -> None:
    if response.status_code != expected:
        raise RuntimeError(
            f"{label} failed: expected {expected}, got {response.status_code}. Body: {response.text}"
        )


def login(client: httpx.Client, base_url: str, email: str, password: str) -> str:
    response = client.post(
        f"{base_url}/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert_status(response, 200, f"login {email}")
    data = response.json()
    return data["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def main() -> int:
    parser = argparse.ArgumentParser(description="AcademiCode API smoke test")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Backend base URL")
    args = parser.parse_args()
    base_url = args.base_url.rstrip("/")

    with httpx.Client(timeout=30.0) as client:
        print("[1/10] Health check")
        health = client.get(f"{base_url}/health")
        assert_status(health, 200, "health")

        print("[2/10] Professor login")
        prof_token = login(client, base_url, PROF_EMAIL, PROF_PASSWORD)

        print("[3/10] Professor me")
        me = client.get(f"{base_url}/api/v1/auth/me", headers=auth_headers(prof_token))
        assert_status(me, 200, "prof me")

        print("[4/10] Professor list courses")
        courses_resp = client.get(f"{base_url}/api/v1/courses", headers=auth_headers(prof_token))
        assert_status(courses_resp, 200, "list courses")
        courses = courses_resp.json()
        if not courses:
            raise RuntimeError("No courses found. Run seed_demo_data.py first.")
        course = courses[0]
        course_id = course["id"]

        print("[5/10] Assignment fetch and question discovery")
        assignments_resp = client.get(
            f"{base_url}/api/v1/courses/{course_id}/assignments",
            headers=auth_headers(prof_token),
        )
        assert_status(assignments_resp, 200, "list assignments")
        assignments = assignments_resp.json()
        if not assignments:
            raise RuntimeError("No assignments found. Run seed_demo_data.py first.")

        assignment_id = assignments[0]["id"]
        assignment_detail = client.get(
            f"{base_url}/api/v1/assignments/{assignment_id}",
            headers=auth_headers(prof_token),
        )
        assert_status(assignment_detail, 200, "assignment detail")
        question_id = assignment_detail.json()["questions"][0]["id"]

        print("[6/10] Student login")
        student_token = login(client, base_url, STUDENT_EMAIL, STUDENT_PASSWORD)

        print("[7/10] Student run code preview")
        run_resp = client.post(
            f"{base_url}/api/v1/questions/{question_id}/run",
            headers=auth_headers(student_token),
            json={
                "question_id": question_id,
                "language": "python",
                "code": "a, b = map(int, input().split())\\nprint(a + b)",
            },
        )
        assert_status(run_resp, 200, "run preview")

        print("[8/10] Student submit assignment")
        submit_resp = client.post(
            f"{base_url}/api/v1/questions/{question_id}/submit",
            headers=auth_headers(student_token),
            json={"language": "python", "code": "a, b = map(int, input().split())\\nprint(a + b)"},
        )
        assert_status(submit_resp, 201, "submit")
        submission_id = submit_resp.json()["id"]

        print("[9/10] Student fetch submission")
        sub_detail = client.get(
            f"{base_url}/api/v1/submissions/{submission_id}",
            headers=auth_headers(student_token),
        )
        assert_status(sub_detail, 200, "submission detail")

        print("[10/10] Optional exam flow")
        exams_resp = client.get(
            f"{base_url}/api/v1/courses/{course_id}/exams",
            headers=auth_headers(student_token),
        )
        assert_status(exams_resp, 200, "list exams")
        exams = exams_resp.json()
        if exams:
            exam_id = exams[0]["id"]
            start_session = client.post(
                f"{base_url}/api/v1/exams/{exam_id}/start-session",
                headers=auth_headers(student_token),
            )
            if start_session.status_code in (200, 201):
                session_payload = start_session.json()
                if session_payload.get("question_order"):
                    exam_question_id = session_payload["question_order"][0]
                    exam_submit = client.post(
                        f"{base_url}/api/v1/questions/{exam_question_id}/submit",
                        headers=auth_headers(student_token),
                        json={"language": "python", "code": "x, y = map(int, input().split())\\nprint(x * y)"},
                    )
                    if exam_submit.status_code not in (200, 201):
                        print(f"Exam submit skipped/warn: {exam_submit.status_code} {exam_submit.text}")
            else:
                print(f"Exam session skipped/warn: {start_session.status_code} {start_session.text}")

        print("Smoke test passed.")
        return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Smoke test failed: {exc}")
        raise SystemExit(1)
