# Technical Implementation Document (TID)
## AI-Powered Academic Coding Platform

Document Version: 1.0  
Date: June 20, 2026  
Status: Pre-Implementation Blueprint  
Input Reference: 01_BUSINESS_CONTEXT_DOCUMENT.md

---

## 1. Purpose and Scope

This document defines the technical implementation approach before coding begins. It translates business and product context into an execution-ready engineering plan for MVP delivery and pilot launch.

In scope:
- MVP architecture and component design
- Data model and storage strategy
- API contracts and service boundaries
- Security and compliance implementation controls
- DevSecOps and environment setup
- Testing strategy and quality gates
- Rollout plan, operations, and observability

Out of scope for this document:
- Final UI wireframes
- Vendor procurement decisions
- Final legal policy text
- Detailed sprint task board (to be generated from this document)

---

## 2. Guiding Constraints and Principles

### 2.1 Constraints from BCD
- Pilot timeline: MVP and UAT by mid-July 2026; go-live first week of August 2026
- Pilot volume: 2 courses, about 75 students, concurrency target around 100 users
- Cost guardrail: $0 to $50/month during build and pilot
- v1 language scope: Python and R (SQL deferred)
- v1 integrations: no external deep integrations; CSV-based exchange only
- Data residency: US-only hosting for pilot

### 2.2 Architecture Principles
- Reliability over feature breadth for launch-critical paths
- Deterministic grading first; AI as controlled augmentation
- Secure by default with auditable privileged actions
- Modular boundaries to reduce rewrite during post-pilot scale
- Config-driven course behavior; no hardcoded course-specific logic
- Keep operational footprint low to fit solo-operator model

---

## 3. Solution Architecture Overview

### 3.1 High-Level Logical Architecture

1. Presentation Layer
- Web App (student/professor/TA/admin)
- Responsive UI including mobile web

2. Application Layer
- Auth and Access Service
- Course and Content Service
- Submission Service
- Grading Orchestrator Service
- AI Tutor Service
- Notification Service
- Reporting and Analytics Service
- Audit and Governance Service

3. Execution Layer
- Sandboxed Code Runner (Python and R)
- Deterministic Test Engine
- AI Scoring Adapter

4. Data Layer
- Relational DB (PostgreSQL)
- Object Storage (submission artifacts, logs, exports)
- Cache/Queue (optional lightweight, based on hosting limits)

5. Observability and Operations Layer
- Structured logs
- Metrics and dashboards
- Alerting
- Backup and restore tooling

### 3.2 Recommended Runtime Pattern
- Modular monolith for MVP (single deployable app with bounded modules)
- Internal async job queue for grading and notifications
- Strict module interfaces to allow future service extraction

Rationale: this minimizes ops complexity and cost while preserving architecture extensibility.

---

## 4. Target Technology Stack (MVP)

## 4.1 Backend
- Language: TypeScript (Node.js 20+) or Python 3.11+
- Recommendation: TypeScript for unified API and web integration speed
- Framework: NestJS or Fastify (if TypeScript), FastAPI (if Python)

## 4.2 Frontend
- React + Next.js (App Router) or Vite + React
- Component library: lightweight accessible primitives (avoid heavy paid dependencies)
- Markdown support for authoring editor
- Monaco editor or CodeMirror for in-browser coding

## 4.3 Data and Storage
- PostgreSQL (managed or self-hosted small instance)
- Object storage: S3-compatible bucket for artifacts and backups
- Redis optional for queue/cache if free-tier available; otherwise DB-backed queue

## 4.4 Execution and Sandboxing
- Docker-based isolated execution workers
- Resource limits per run: CPU, memory, wall-clock timeout
- Network egress disabled during code execution unless explicitly required

## 4.5 Observability
- OpenTelemetry instrumentation
- Metrics: Prometheus-compatible
- Dashboards: Grafana or managed equivalent
- Error tracking: Sentry (free tier) optional

## 4.6 CI/CD and Security Tooling
- GitHub Actions
- Dependency scanning: Dependabot + npm/pip audit
- Secret scanning: Gitleaks
- IaC: Terraform (minimal modules)

---

## 5. Module Design and Responsibilities

## 5.1 Auth and Access Module
Responsibilities:
- Registration, login, email verification
- Session and refresh token lifecycle
- RBAC and course-scoped permission checks
- Admin MFA enforcement

Core capabilities:
- Account lockout policy
- Sensitive action re-auth (grade override, role assignment)

## 5.2 Course and Content Module
Responsibilities:
- Course lifecycle: draft, active, archived
- Enrollment via CSV import and invite code
- Assignment and exam authoring
- Rubric and policy configuration

## 5.3 Submission Module
Responsibilities:
- Capture and version submissions
- Attempt tracking and deadline enforcement
- Submission state transitions
- Artifact persistence (source, metadata, execution output)

## 5.4 Grading Orchestrator Module
Responsibilities:
- Trigger deterministic grading
- Trigger AI scoring (when enabled and allowed)
- Compute confidence and route low-confidence to human review
- Enforce delayed release workflow
- Manage retries and fallback behavior

## 5.5 Code Runner Module
Responsibilities:
- Execute Python and R in isolated containers
- Apply runtime limits and sandbox policies
- Return normalized output/error/test result payloads

## 5.6 AI Tutor Module
Responsibilities:
- Contextual hints for practice mode only
- Ground responses in course content where possible
- Enforce no-answer and no-exam policies
- Apply quota and budget controls
- Record response logs for audit and quality review

## 5.7 Feedback and Appeals Module
Responsibilities:
- Feedback release controls
- Appeal submission and status tracking
- Appeal adjudication logging

## 5.8 Reporting Module
Responsibilities:
- Professor dashboard views
- Student progress views
- Operational grading queue and health views
- CSV exports (grades baseline)

## 5.9 Audit Module
Responsibilities:
- Immutable append-only audit events
- Role and grade change traceability
- Exportable audit records for governance

---

## 6. End-to-End Workflow Implementations

## 6.1 Homework Grading Flow
1. Student submits code.
2. Submission persisted with attempt metadata.
3. Grading job enqueued.
4. Deterministic tests execute.
5. AI rubric scoring executes if policy allows and budget available.
6. Composite score and confidence generated.
7. If confidence below threshold, set status to InReview.
8. TA/professor reviews and may override with mandatory reason.
9. Professor releases grades in batch.
10. Notifications sent; student feedback visible.

## 6.2 Exam Flow
1. Exam opens at scheduled time with configured controls.
2. AI tutor disabled at runtime policy layer.
3. Single attempt enforced.
4. Auto-submit on expiry.
5. Same grading pipeline as homework with stricter human finalization.
6. Scores remain hidden until professor release.

## 6.3 Failure and Retry Flow
- Primary strategy: queue and continue non-blocking where possible.
- Retry policy: bounded retries with exponential backoff.
- If still failed: manual rerun workflow for professor/TA/admin.
- All failures and retries logged with correlated trace ID.

---

## 7. Data Architecture and Model

## 7.1 Core Entities
- User
- Role
- Institution (optional single-tenant placeholder)
- Course
- Enrollment
- Assignment
- Exam
- Question
- Rubric
- RubricCriterion
- Submission
- SubmissionAttempt
- TestCase
- Grade
- GradeComponent
- GradeOverride
- Feedback
- Appeal
- Notification
- AuditEvent
- AIInteractionLog
- JobExecutionLog

## 7.2 Key Relationships
- Course has many Assignments and Exams
- Assignment/Exam has many Questions
- User enrolls in Course via Enrollment
- Submission belongs to Question and User and Attempt
- Grade belongs to Submission
- Grade may have many GradeComponents and optional GradeOverride
- Appeal belongs to Grade and User
- AuditEvent references actor + resource + action

## 7.3 Mandatory Data Fields (Selected)
User:
- id, email, name, zid, role, status, emailVerifiedAt, createdAt

Submission:
- id, courseId, assignmentId/examId, questionId, studentId, code, language, attemptNo, submittedAt, state

Grade:
- id, submissionId, deterministicScore, aiScore, totalScore, confidence, status, gradedAt

GradeOverride:
- id, gradeId, actorId, oldScore, newScore, reason, createdAt

AuditEvent:
- id, actorId, action, resourceType, resourceId, beforeJson, afterJson, reason, ipHash, createdAt

## 7.4 Retention and Deletion Implementation
- Soft delete flags on course-level academic records where allowed
- Hard delete restricted to admin workflows
- Audit events immutable and non-deletable
- Retention policy configurable per institution profile (default template support)

---

## 8. API Design Blueprint

## 8.1 API Standards
- REST JSON, versioned paths: /api/v1
- Idempotency for mutating operations where retry is expected
- Pagination for list endpoints
- Correlation ID in request/response headers
- Uniform error envelope

## 8.2 Representative Endpoint Groups
Auth:
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- POST /api/v1/auth/verify-email
- POST /api/v1/auth/refresh

Courses and Enrollments:
- POST /api/v1/courses
- GET /api/v1/courses
- POST /api/v1/courses/{courseId}/enrollments/import-csv
- POST /api/v1/courses/{courseId}/tas

Authoring:
- POST /api/v1/courses/{courseId}/assignments
- POST /api/v1/courses/{courseId}/exams
- POST /api/v1/assignments/{id}/publish

Submissions and Grading:
- POST /api/v1/questions/{questionId}/submissions
- POST /api/v1/submissions/{id}/grade
- GET /api/v1/grading/queue
- POST /api/v1/grades/{id}/override
- POST /api/v1/grades/{id}/release

Appeals:
- POST /api/v1/grades/{id}/appeals
- POST /api/v1/appeals/{id}/resolve

Reporting:
- GET /api/v1/reports/courses/{id}/dashboard
- GET /api/v1/reports/courses/{id}/grades-export.csv

Audit:
- GET /api/v1/audit/events

## 8.3 Error Handling Contract
Standard error body:
- code
- message
- details
- correlationId
- timestamp

---

## 9. Security Implementation Plan

## 9.1 Identity and Access Controls
- JWT access tokens + refresh token rotation
- Password hashing via Argon2 or bcrypt with secure parameters
- Email verification required before course participation
- Admin MFA mandatory
- Course-scoped authorization checks in middleware and service layer

## 9.2 Data Protection Controls
- TLS enforced at ingress and internal service communication where applicable
- Secrets stored in managed secret store
- PII minimization and field-level masking in logs
- Optional encryption-at-rest toggle planned for post-pilot hardening

## 9.3 Grading Governance Controls
- Override requires reason; cannot bypass via API
- Grade release gate enforced by policy state machine
- Exam-mode AI access hard-blocked at API and UI layers

## 9.4 Audit and Forensics
- Append-only audit sink
- Sensitive actions captured with before/after snapshot
- Export API with role restrictions

## 9.5 Security Test Controls
- OWASP ASVS-lite checklist for MVP
- Static dependency vulnerability scan each pull request
- Secret scan on push
- Basic abuse-rate tests for login and submission endpoints

---

## 10. AI and Grading Implementation Strategy

## 10.1 Deterministic First
- Deterministic tests produce baseline score and pass/fail trace.
- Deterministic pipeline must always run, even if AI unavailable.

## 10.2 AI Scoring Adapter
- AI scoring only for configured rubric dimensions.
- Input pack includes: rubric criteria, submission code, deterministic result summary.
- Output normalized into structured schema with confidence score and rationale.

## 10.3 Confidence and Routing
- Confidence threshold policy configurable per course.
- Low confidence routes to human review queue.
- All exam grades require human finalization before release.

## 10.4 AI Cost Controls
- Per-student quota counters
- Per-course monthly token budget
- Response length caps
- Deterministic fallback when budget exhausted

## 10.5 AI Safety Controls
- Prompt templates prevent answer dumping in practice mode
- Hard disable in exam mode
- Content moderation pass for generated guidance
- Logging and replay for dispute analysis

---

## 11. Environment, Infrastructure, and Deployment

## 11.1 Environment Strategy
MVP environments:
- Dev
- Prod

Pragmatic recommendation:
- Add lightweight Preview/UAT branch deployments if free-tier permits (optional but recommended for exam-critical changes).

## 11.2 Deployment Topology (MVP)
- Single region US deployment
- Web app + API app container
- Worker container for grading and notifications
- PostgreSQL instance
- Object storage bucket
- Monitoring stack

## 11.3 Infrastructure as Code Baseline
Terraform modules:
- network
- compute service
- database
- object storage
- secret store
- monitoring alerts

## 11.4 Release and Rollback
- Bi-weekly release cadence
- Freeze windows around exams
- Blue/green-lite or rolling deploy with health checks
- Rollback script tested monthly

---

## 12. DevSecOps Pipeline Design

## 12.1 CI Stages
1. Lint and format checks
2. Unit tests
3. Integration tests (critical paths)
4. Dependency and secret scans
5. Build artifacts
6. Deploy (gated)

## 12.2 CD Controls
- Protected main branch
- Mandatory review approval
- Required status checks
- Production deploy manual approval

## 12.3 Artifact and Versioning
- Semantic versioning
- Tagged releases
- Changelog generation

---

## 13. Observability and Operational Readiness

## 13.1 Logging Standards
- JSON structured logs
- Required fields: timestamp, level, service, message, userIdHash, courseId, correlationId

## 13.2 Metrics (Minimum)
Application:
- request_count, error_rate, latency_p95

Grading:
- grading_queue_depth
- grading_duration_p95
- low_confidence_ratio
- grading_failure_count

AI:
- ai_requests
- ai_tokens_used
- ai_budget_remaining
- ai_fallback_count

Security:
- failed_login_count
- lockout_events
- privilege_change_events

## 13.3 Alerts
- API error rate > threshold
- Queue depth exceeds threshold
- Grading failure spike
- Exam window degradation
- Backup job failure

## 13.4 Runbooks
Mandatory runbooks before go-live:
- deployment rollback
- grading backlog recovery
- exam incident triage
- database restore drill
- AI provider outage fallback

---

## 14. Testing and Quality Strategy

## 14.1 Test Pyramid
- Unit tests: domain logic, policy engines, scoring calculators
- Integration tests: auth, RBAC, submission, grading flow, override workflow
- End-to-end tests: student submit -> grade -> release -> appeal

## 14.2 Critical Test Scenarios
1. Exam mode blocks AI tutor access
2. Late submission policy enforcement variants
3. Grade override must require reason and audit entry
4. Low-confidence routing correctness
5. Retry and manual rerun failure pathway
6. CSV import validation and error reporting
7. Access boundaries across courses

## 14.3 Performance and Reliability Tests
- Concurrency load test up to 100 simultaneous active users
- Grading throughput and queue stability test
- Chaos-lite test: temporary AI adapter failure

## 14.4 Exit Quality Gates (MVP)
- All P0 tests pass
- No critical security vulnerabilities open
- Grading deterministic pipeline stable under load
- Audit trail verified for privileged actions
- Runbook dry-run complete

---

## 15. Implementation Phasing and Milestones

## 15.1 Phase 0: Foundation (Week 1)
Deliverables:
- Repo setup, CI baseline, IaC baseline
- Auth skeleton, RBAC middleware
- Core schema migration setup

## 15.2 Phase 1: Core Learning and Submission (Week 2)
Deliverables:
- Course, assignment, question CRUD
- Editor integration
- Submission storage and states

## 15.3 Phase 2: Grading Engine and HITL (Week 3)
Deliverables:
- Deterministic test engine
- AI scoring adapter + confidence routing
- Review queue and override flow
- Audit logging

## 15.4 Phase 3: Exam and Policies (Week 4)
Deliverables:
- Exam mode controls
- No-AI exam enforcement
- Time limits and auto-submit
- Delayed release workflows

## 15.5 Phase 4: Dashboards, Notifications, and Hardening (Week 5)
Deliverables:
- Professor and student dashboard MVP
- CSV exports
- Notifications
- Performance and reliability tuning

## 15.6 Phase 5: UAT and Go-Live Readiness (Week 6)
Deliverables:
- UAT fixes
- Runbook validation
- Production readiness checklist sign-off

---

## 16. Delivery Team and Role Plan

Current model:
- Product and Engineering Lead: Venkata
- Academic Lead: Biagio

Recommended minimum execution support (even part-time):
- QA/UAT support (TA or collaborator)
- Ops backup during exam windows

---

## 17. Open Technical Decisions and Resolution Deadlines

1. Reliability operating mode for exam windows
- Option A: strict exam-window on-call and formal response targets
- Option B: relax 99.9 target to align with best-effort operations
- Option C: hybrid with explicit scheduled support windows
- Deadline: before architecture freeze

2. AI provider selection
- Evaluate quality, latency, token cost, uptime
- Deadline: before AI adapter implementation

3. Encryption-at-rest posture
- Keep accepted pilot risk or enable now if cost permits
- Deadline: before production data onboarding

4. Preview/UAT environment addition
- Decide whether to add lightweight pre-prod environment
- Deadline: before first production deployment

---

## 18. Technical Risk Register and Mitigations

1. Grading inconsistency risk
- Mitigation: deterministic-first, confidence routing, manual finalization gates

2. Single-operator ops risk
- Mitigation: runbooks, automation, exam-window support protocol, backup contact

3. Budget pressure risk
- Mitigation: cost telemetry, strict AI quotas, defer non-critical infra

4. Security incident risk
- Mitigation: RBAC hardening, audit coverage, secret management, vulnerability scans

5. Release risk near exams
- Mitigation: freeze windows and rollback rehearsals

---

## 19. Definition of Ready and Definition of Done

## 19.1 Definition of Ready (Feature)
- Clear acceptance criteria
- Security and audit implications identified
- Test cases defined
- Data model changes reviewed

## 19.2 Definition of Done (Feature)
- Code merged with review
- Tests passing in CI
- Observability hooks added
- Documentation updated
- No unresolved P0/P1 defects

---

## 20. Pre-Implementation Checklist

- [ ] Architecture style confirmed (modular monolith for MVP)
- [ ] Stack decision finalized (TypeScript vs Python backend)
- [ ] AI provider selected
- [ ] Reliability model decision documented
- [ ] Security exception register approved
- [ ] Core schema approved
- [ ] API contracts reviewed
- [ ] CI/CD baseline active
- [ ] Runbook templates created

---

## 21. Transition to Build Artifacts

This TID should be decomposed into the following next artifacts before coding begins:
1. System architecture diagram set (context, container, component)
2. API specification document (OpenAPI)
3. Data model document (ERD + migration plan)
4. Security architecture and threat model
5. Test plan and test case matrix
6. Delivery backlog (epics, features, stories)
7. Production readiness checklist

---

## 22. Approval and Sign-Off

Technical Owner: Venkata  
Academic/Business Approver: Biagio  

Approval confirms readiness to begin implementation planning and sprint execution.

