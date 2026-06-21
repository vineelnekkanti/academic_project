"""Initial schema — all tables.

Revision ID: 001
Revises: 
Create Date: 2026-06-20 00:00:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── users ──────────────────────────────────────────────────────────────
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(320), unique=True, nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('zid', sa.String(20), nullable=True),
        sa.Column('role', sa.String(30), nullable=False, server_default='STUDENT'),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('email_verified', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('email_verification_token', sa.String(128), nullable=True),
        sa.Column('failed_login_attempts', sa.Integer, nullable=False, server_default='0'),
        sa.Column('locked_until', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean, nullable=False, server_default='false'),
    )
    op.create_index('ix_users_email', 'users', ['email'])

    # ── refresh_tokens ─────────────────────────────────────────────────────
    op.create_table(
        'refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(64), unique=True, nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── courses ─────────────────────────────────────────────────────────────
    op.create_table(
        'courses',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('professor_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('code', sa.String(20), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('term', sa.String(50), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='DRAFT'),
        sa.Column('default_language', sa.String(20), nullable=False, server_default='python'),
        sa.Column('enroll_code', sa.String(16), unique=True, nullable=False),
        sa.Column('late_submission_policy', sa.String(30), nullable=False, server_default='penalize'),
        sa.Column('late_penalty_percent_per_day', sa.Float, nullable=False, server_default='10'),
        sa.Column('resubmission_policy', sa.String(30), nullable=False, server_default='best'),
        sa.Column('appeal_window_days', sa.Integer, nullable=False, server_default='7'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean, nullable=False, server_default='false'),
    )

    # ── enrollments ─────────────────────────────────────────────────────────
    op.create_table(
        'enrollments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(20), nullable=False, server_default='STUDENT'),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('enrolled_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_unique_constraint('uq_enrollment_course_user', 'enrollments', ['course_id', 'user_id'])

    # ── assignments ─────────────────────────────────────────────────────────
    op.create_table(
        'assignments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('status', sa.String(30), nullable=False, server_default='DRAFT'),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('due_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('max_attempts', sa.Integer, nullable=False, server_default='3'),
        sa.Column('total_points', sa.Float, nullable=False, server_default='0'),
        sa.Column('grading_confidence_threshold', sa.Float, nullable=False, server_default='0.85'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean, nullable=False, server_default='false'),
    )

    # ── exams ───────────────────────────────────────────────────────────────
    op.create_table(
        'exams',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('courses.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('status', sa.String(30), nullable=False, server_default='DRAFT'),
        sa.Column('starts_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('ends_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('duration_minutes', sa.Integer, nullable=False, server_default='60'),
        sa.Column('total_points', sa.Float, nullable=False, server_default='0'),
        sa.Column('randomize_questions', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('show_hints', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('ai_tutor_enabled', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('auto_submit_on_expiry', sa.Boolean, nullable=False, server_default='true'),
        sa.Column('grading_confidence_threshold', sa.Float, nullable=False, server_default='0.85'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean, nullable=False, server_default='false'),
    )

    # ── questions ───────────────────────────────────────────────────────────
    op.create_table(
        'questions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('assignment_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('assignments.id', ondelete='CASCADE'), nullable=True),
        sa.Column('exam_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('exams.id', ondelete='CASCADE'), nullable=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('body', sa.Text, nullable=False),
        sa.Column('question_type', sa.String(30), nullable=False, server_default='CODE'),
        sa.Column('language', sa.String(20), nullable=True),
        sa.Column('starter_code', sa.Text, nullable=True),
        sa.Column('points', sa.Float, nullable=False),
        sa.Column('order_index', sa.Integer, nullable=False, server_default='0'),
        sa.Column('options', postgresql.JSONB, nullable=True),
        sa.Column('correct_answer', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── test_cases ──────────────────────────────────────────────────────────
    op.create_table(
        'test_cases',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('question_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('questions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('input_data', sa.Text, nullable=True),
        sa.Column('expected_output', sa.Text, nullable=False),
        sa.Column('is_hidden', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('points', sa.Float, nullable=False, server_default='1'),
        sa.Column('order_index', sa.Integer, nullable=False, server_default='0'),
    )

    # ── rubrics ─────────────────────────────────────────────────────────────
    op.create_table(
        'rubrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('assignment_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('assignments.id', ondelete='CASCADE'), nullable=True),
        sa.Column('exam_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('exams.id', ondelete='CASCADE'), nullable=True),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('deterministic_weight', sa.Float, nullable=False, server_default='0.7'),
        sa.Column('ai_weight', sa.Float, nullable=False, server_default='0.3'),
    )

    # ── rubric_criteria ──────────────────────────────────────────────────────
    op.create_table(
        'rubric_criteria',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('rubric_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('rubrics.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('max_points', sa.Float, nullable=False),
        sa.Column('ai_hint', sa.Text, nullable=True),
        sa.Column('order_index', sa.Integer, nullable=False, server_default='0'),
    )

    # ── submissions ──────────────────────────────────────────────────────────
    op.create_table(
        'submissions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('question_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('courses.id'), nullable=False),
        sa.Column('assignment_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('assignments.id'), nullable=True),
        sa.Column('exam_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('exams.id'), nullable=True),
        sa.Column('code', sa.Text, nullable=False),
        sa.Column('language', sa.String(20), nullable=False),
        sa.Column('attempt_number', sa.Integer, nullable=False, server_default='1'),
        sa.Column('state', sa.String(30), nullable=False, server_default='SUBMITTED'),
        sa.Column('execution_output', sa.Text, nullable=True),
        sa.Column('execution_error', sa.Text, nullable=True),
        sa.Column('execution_time_ms', sa.Integer, nullable=True),
        sa.Column('is_late', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_submission_student_question', 'submissions', ['student_id', 'question_id'])

    # ── exam_sessions ────────────────────────────────────────────────────────
    op.create_table(
        'exam_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('exam_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('exams.id', ondelete='CASCADE'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('was_auto_submitted', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('question_order', postgresql.JSONB, nullable=True),
    )
    op.create_unique_constraint('uq_exam_session_student', 'exam_sessions', ['exam_id', 'student_id'])

    # ── grades ───────────────────────────────────────────────────────────────
    op.create_table(
        'grades',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('submission_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('submissions.id'), nullable=False, unique=True),
        sa.Column('deterministic_score', sa.Float, nullable=True),
        sa.Column('ai_score', sa.Float, nullable=True),
        sa.Column('total_score', sa.Float, nullable=False),
        sa.Column('max_score', sa.Float, nullable=False),
        sa.Column('confidence', sa.Float, nullable=True),
        sa.Column('ai_rationale', sa.Text, nullable=True),
        sa.Column('test_results', postgresql.JSONB, nullable=True),
        sa.Column('status', sa.String(30), nullable=False, server_default='PENDING'),
        sa.Column('graded_by_model', sa.String(100), nullable=True),
        sa.Column('reviewed_by_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── grade_components ─────────────────────────────────────────────────────
    op.create_table(
        'grade_components',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('grade_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('grades.id', ondelete='CASCADE'), nullable=False),
        sa.Column('criterion_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('criterion_name', sa.String(255), nullable=False),
        sa.Column('earned_points', sa.Float, nullable=False),
        sa.Column('max_points', sa.Float, nullable=False),
        sa.Column('rationale', sa.Text, nullable=True),
    )

    # ── grade_overrides ──────────────────────────────────────────────────────
    op.create_table(
        'grade_overrides',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('grade_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('grades.id', ondelete='CASCADE'), nullable=False),
        sa.Column('overridden_by_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('old_score', sa.Float, nullable=False),
        sa.Column('new_score', sa.Float, nullable=False),
        sa.Column('reason', sa.Text, nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── feedback ─────────────────────────────────────────────────────────────
    op.create_table(
        'feedback',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('grade_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('grades.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('auto_feedback', sa.Text, nullable=True),
        sa.Column('instructor_feedback', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── appeals ──────────────────────────────────────────────────────────────
    op.create_table(
        'appeals',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('grade_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('grades.id'), nullable=False),
        sa.Column('student_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('reason', sa.Text, nullable=False),
        sa.Column('evidence_code', sa.Text, nullable=True),
        sa.Column('status', sa.String(30), nullable=False, server_default='OPEN'),
        sa.Column('adjusted_score', sa.Float, nullable=True),
        sa.Column('resolved_by_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('resolution_notes', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    # ── audit_events ─────────────────────────────────────────────────────────
    op.create_table(
        'audit_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('resource_type', sa.String(50), nullable=False),
        sa.Column('resource_id', sa.String(100), nullable=True),
        sa.Column('actor_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('ip_hash', sa.String(64), nullable=True),
        sa.Column('before_snapshot', postgresql.JSONB, nullable=True),
        sa.Column('after_snapshot', postgresql.JSONB, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_audit_events_course_id', 'audit_events', ['course_id'])
    op.create_index('ix_audit_events_actor_id', 'audit_events', ['actor_id'])

    # ── ai_interaction_logs ───────────────────────────────────────────────────
    op.create_table(
        'ai_interaction_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('student_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('question_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('course_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('prompt_hash', sa.String(64), nullable=False),
        sa.Column('response_preview', sa.String(500), nullable=True),
        sa.Column('tokens_used', sa.Integer, nullable=False, server_default='0'),
        sa.Column('model_used', sa.String(100), nullable=True),
        sa.Column('hint_number', sa.Integer, nullable=True),
        sa.Column('flagged_for_review', sa.Boolean, nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index('ix_ai_logs_student_date', 'ai_interaction_logs', ['student_id', 'created_at'])

    # ── job_execution_logs ────────────────────────────────────────────────────
    op.create_table(
        'job_execution_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('submission_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('submissions.id'), nullable=True),
        sa.Column('job_type', sa.String(50), nullable=False),
        sa.Column('status', sa.String(30), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('finished_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('error_message', sa.Text, nullable=True),
    )


def downgrade() -> None:
    for table in [
        'job_execution_logs', 'ai_interaction_logs', 'audit_events',
        'appeals', 'feedback', 'grade_overrides', 'grade_components', 'grades',
        'exam_sessions', 'submissions', 'rubric_criteria', 'rubrics',
        'test_cases', 'questions', 'exams', 'assignments',
        'enrollments', 'courses', 'refresh_tokens', 'users',
    ]:
        op.drop_table(table)
