from fastapi import APIRouter

from app.api.v1 import auth, courses, assignments, submissions, grading, ai_tutor, reports, audit, content

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(courses.router)
api_router.include_router(assignments.router)
api_router.include_router(submissions.router)
api_router.include_router(grading.router)
api_router.include_router(ai_tutor.router)
api_router.include_router(reports.router)
api_router.include_router(audit.router)
api_router.include_router(content.router)
