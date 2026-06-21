# Business Context Document (BCD)
## AI-Powered Academic Coding Platform

**Document Version:** 1.0 (Discovery Phase)  
**Last Updated:** June 19, 2026  
**Status:** Provisional - Ready for Technical Design Review  
**Prepared By:** Discovery Workshop (Venkata + Professor Biagio)

---

## 1. Executive Summary

This document captures the business, user, technical, and operational context for a greenfield AI-powered coding platform designed for university education. The platform will serve professors and students in a pilot cohort at one US university, targeting Fall 2026 launch with two classes and approximately 75 students.

**Primary objective:** Deliver a cost-efficient proof-of-concept that demonstrates superior auto-grading accuracy and enhanced student learning experience, paving the way for multi-university commercial expansion post-pilot.

**Target outcomes (Year 1):**
- Live pilot deployment in Fall 2026 for 2 courses (75 students)
- Auto-grading accuracy >= 95% with < 2% critical false positives
- Reliable alternative to current manual/regex-based workflow
- Foundation for post-pilot commercialization strategy

**Key constraints:**
- Budget: $0–$50/month during build + pilot
- Timeline: MVP + UAT by mid-July 2026; pilot go-live first week of August 2026
- Platform: web-based, Python + R coding focus (SQL deferred)
- Scope: 5 core capabilities + basic dashboards (mobile web included, native app deferred)

---

## 2. Business Problem and Strategic Context

### 2.1 Current State Pain Points

Today, coding education at pilot universities relies on fragmented, manual processes:

| Pain Point | Current Approach | Impact |
|---|---|---|
| **Content authoring** | Manual Quarto/Rmd files deployed to Netlify | 2–3 hours per assignment; difficult for non-technical professors |
| **Code execution and feedback** | Static website with Run Code button; regex-based scoring rules | Instant basic feedback but limited depth; errors not caught |
| **Homework grading** | Manual CSV export; professor grades locally | 2–5 hours per assignment; inconsistent rubrics; lost submissions |
| **Exam delivery** | Lockdown browser launched from Blackboard; static website | Fragmented workflow; limited integrity controls; manual grading after exam |
| **Student support** | None; students stuck on problems must wait for office hours | High frustration; wasted study time; passive learning |
| **Consistency** | No unified platform; each course uses ad-hoc tools | Professors reinvent workflows; poor data collection for insights |

### 2.2 Strategic Alignment

The platform supports university strategic goals to:
- **Improve learning outcomes** through personalized AI-assisted guidance and faster feedback loops
- **Increase faculty productivity** by automating grading and freeing time for research and mentorship
- **Enable scalable teaching** through self-service, platform-mediated learning (vs. one-on-one support)
- **Support institutional innovation** in digital teaching and assessment
- **Build commercial revenue stream** through SaaS licensing post-pilot

### 2.3 Market Opportunity

- **Problem severity:** Coding education quality and faculty time constraints are critical blockers in many universities
- **Competitive gap:** Existing platforms (LeetCode, Coursera, GitHub Classroom) lack institutional integration or have weak auto-grading or weak pedagogy
- **Pilot university advantage:** Early partnership provides proof-of-concept, testimonials, and direct feedback for refinement
- **Post-pilot expansion:** Potential to license platform to 50–500 similar US institutions within 3–5 years

---

## 3. Goals, Objectives, and Success Metrics

### 3.1 Primary Objective Hierarchy (Year 1)

1. **Cost-efficient POC delivery** — Minimize infrastructure and operational overhead while proving core concept
2. **Learning outcome improvement** — Demonstrate measurable learning gains vs. current baseline
3. **Faculty grading productivity** — Save professors measurable time on grading and feedback
4. **Pilot adoption and engagement** — Achieve high platform usage and student satisfaction
5. **Revenue/commercial validation** — Validate willingness-to-pay post-pilot (not primary Year 1 driver)

### 3.2 Pilot Success Criteria (Qualitative + Provisional Quantitative)

| Area | Success Indicator | Baseline | Target | Owner |
|---|---|---|---|---|
| **Auto-grading accuracy** | Agreement vs. instructor gold rubric | N/A | ≥95% overall, <2% critical false positives | Venkata |
| **Grading turnaround** | Time from submission to feedback | 24–72 hours manual | <10 min queued auto-grade + <4 hours manual review | Venkata |
| **Student engagement** | Weekly active users / enrolled | TBD | ≥75% weekly active in coding sections | Professor |
| **Student learning** | TBD metric (completion, score lift, or error reduction) | Baseline from first week | Measurable improvement by semester end | Professor |
| **System reliability** | Uptime during exam windows | N/A | 99.0% baseline (99.9% target for exams, see risk) | Venkata |
| **Cost efficiency** | Monthly infrastructure spend | $0 | ≤$50/month during build + pilot | Venkata |
| **Faculty satisfaction** | Net Promoter Score or qualitative feedback | N/A | Positive feedback; willing to continue pilot | Professor |

**Note:** KPI baselines, cadence, and measurement methods are provisional; final quantified gates to be locked before production scale.

### 3.3 Strategic KPIs (Tracked but Not Go/No-Go for Pilot)

- **Grading consistency:** Standard deviation of scores across TAs/AI
- **AI tutor usage:** % of students accessing hints; average hints per student per assignment
- **Course completion:** % of students completing assignments; exam pass rates
- **Cost per active student:** Monthly spend ÷ peak concurrent users
- **Operational incidents:** Count and severity during exam windows

---

## 4. Stakeholders and Governance

### 4.1 Stakeholder Matrix

| Role | Name | Organization | Responsibility | Authority | Interest |
|---|---|---|---|---|---|
| **Primary Owner** | Venkata | Founder/Developer | Overall product delivery, architecture, operations | Final decision: scope, security, go-live | High |
| **Academic Lead** | Biagio (Prof) | University Partner | Course curriculum, grading standards, user feedback | Final decision: pedagogy, rubrics, course policy | High |
| **Backup Decision Maker** | Biagio (Prof) | University Partner | Escalation if Venkata unavailable | Escalation authority for urgent decisions | Medium |
| **Operations Owner** | Venkata | Founder/Developer | Runtime support, monitoring, incident response | Triage and resolution of platform issues | High |
| **Teaching Partner** | Prof Colleagues | University Partner | Content authoring, student feedback collection | Advisory input on feature prioritization | Medium |

### 4.2 Decision Authority by Domain

| Domain | Authority | Approval Required | Escalation |
|---|---|---|---|
| **Product scope & v1 features** | Venkata | Biagio review | N/A (joint decision) |
| **Architecture & security** | Venkata | Security best-practice alignment (self-review) | Biagio if legal/privacy concern |
| **Grading policy & rubrics** | Biagio | Venkata implementation review | Joint decision if conflict |
| **Production go-live & rollback** | Venkata | Biagio sign-off | Joint if critical defects |
| **Student/course policies** | Biagio | Venkata system feasibility check | Joint decision |
| **Budget & vendor decisions** | Venkata | Biagio advisory | Escalate if exceeds $50/month |

### 4.3 RACI Sketch (Core Workflows)

| Activity | Venkata | Biagio | Notes |
|---|---|---|---|
| **Product roadmap** | A | C | Accountable (Venkata); consulted (Biagio) |
| **Architecture design** | A | C | Accountable (Venkata); consulted (Biagio) |
| **Security review** | A | I | Accountable (Venkata); informed (Biagio) |
| **Grading engine design** | R | A | Responsible (Venkata); accountable (Biagio) |
| **Content authoring** | R | A | Responsible (Venkata build tooling); accountable (Biagio content) |
| **UAT & go-live approval** | R | A | Responsible (Venkata testing); accountable (Biagio approval) |
| **Operations/incident response** | A | I | Accountable (Venkata); informed (Biagio) |

---

## 5. User Personas and Roles

### 5.1 User Groups and Roles

| Role | Primary Purpose | Key Responsibilities | Technical Level | v1 Must-Have |
|---|---|---|---|---|
| **Student** | Learn, practice, submit assignments, take exams | Code submission, exam completion, view feedback, appeal grades | Beginner to intermediate | Yes |
| **Professor** | Design courses, create content, define rubrics, review/finalize grades | Course creation, assignment/exam authoring, rubric definition, grading review/override, student management | Technical to advanced | Yes |
| **TA (Teaching Assistant)** | Support grading and student assistance | Grade review, partial grading, feedback provision, student support | Intermediate to technical | Yes |
| **Platform Admin** | System configuration, user provisioning, operational oversight | Grant professor access, manage platform config, monitor health | Advanced | Yes |
| **Department Head** | Institutional oversight (optional early) | Monitor course health, view aggregated stats | Any | No (deferred) |

### 5.2 Primary Personas (v1 Focus)

#### **Persona 1: Professor Maya**
- **Background:** Data science professor, 10 years teaching, technical but limited platform design experience
- **Goals:** Efficiently teach Python + R coding; grade homework/exams quickly; understand student struggles
- **Pain points:** Spends 8+ hours/week on grading; inconsistent feedback; students resubmit same errors; difficult to track common mistakes
- **Behaviors:** Prefers UI over code when possible; creates rubrics in spreadsheets; manually runs student code
- **Platform needs:** Easy course setup, template-based assignments, auto-grading with configurable rubrics, quick feedback override, bulk-grade export

#### **Persona 2: Student Alex**
- **Background:** Freshman, new to programming, learning Python for data analytics
- **Goals:** Learn to code, pass assignments, understand mistakes quickly, get personalized help when stuck
- **Pain points:** Doesn't know where to start on complex problems; waits days for feedback; doesn't understand error messages; office hours are limited
- **Behaviors:** Learns by trial-and-error; copies examples; asks ChatGPT (sometimes gets wrong answers)
- **Platform needs:** Interactive coding environment, instant feedback, hints/guidance without full answers, clear error messages, accessible mobile experience

#### **Persona 3: TA Jordan**
- **Background:** Senior undergrad or grad student, experienced coder, but new to academic support
- **Goals:** Help students, review work fairly, support professor with grading
- **Pain points:** Inconsistent grading standards; manually checking 50+ submissions per week; not sure if AI grades are fair; no good way to provide personalized feedback
- **Behaviors:** Detail-oriented; wants to be fair; nervous about automation; checks professor's work
- **Platform needs:** Clear rubric guidance, override capability with reason-tracking, audit trail of grade changes, dashboard showing grading status

### 5.3 Role Permission Model (v1)

**Hierarchy:** Platform Admin → Professor → TA → Student

| Action | Platform Admin | Professor | TA | Student |
|---|---|---|---|---|
| **Create/edit course** | All | Own courses | N | N |
| **Manage students** | All | Own courses | Own courses (delegated) | N |
| **Create assignments/exams** | N | Own courses | N | N |
| **Define/edit rubrics** | N | Own courses | View/advisory | N |
| **View submissions** | All | Own courses | Own courses | Own submission |
| **Auto-grade submissions** | (system) | (system) | (system) | N |
| **Approve/finalize grades** | N | Own courses | Own courses (advisory) | N |
| **Override grades** | N | Own courses (audit required) | Own courses (audit required) | N |
| **View all grades/reports** | All | Own courses | Own courses | Own grades |
| **Grant TA role** | All | Own courses | N | N |
| **Access platform config** | All | N | N | N |
| **View audit logs** | All | Own courses | Own courses | N |

---

## 6. Current State Analysis

### 6.1 Existing Environment and Toolchain

| Component | Current Tool/Approach | Limitation | Migration Path |
|---|---|---|---|
| **Content platform** | Quarto + Rmd files | Manual file management; limited interactivity | Migrate to unified platform authoring |
| **Hosting** | Netlify static site | No backend logic; limited versioning | Transition to platform-managed content |
| **Code execution** | Browser-based JS executor (R/Python) | Limited to simple code; no external packages well | Expand to backend grading engine |
| **Feedback** | Regex-based scoring rules (manual) | Brittle; inconsistent; takes hours per assignment | Replace with AI + deterministic hybrid grading |
| **Exam delivery** | Lockdown browser + Netlify | Fragmented workflow; limited oversight | Integrate exam into unified platform |
| **Grading** | Manual CSV export + professor spreadsheet | Error-prone; no audit trail; 24–72 hour turnaround | Auto-grade with human-in-the-loop review |
| **Feedback delivery** | Blackboard gradebook | Delayed; no personalization | Real-time in-platform feedback |
| **Data storage** | Local files + Blackboard | Siloed; no unified analytics | Centralized course data model |
| **Authentication** | Blackboard SSO / manual email | Works but not integrated to new platform | Local platform accounts + optional SSO later |

### 6.2 Current Workflow (Assignment Example)

1. **Professor authoring** (2–3 hours):
   - Write Quarto Rmd file with questions, starter code, test cases
   - Push to GitHub; Netlify auto-deploys
   - Manual rubric in local spreadsheet or Blackboard

2. **Student interaction** (during class or practice):
   - Student visits Netlify site
   - Types code in browser; clicks "Run Code"
   - Gets regex-based instant feedback (green/red)
   - Submits form with name, email, ZID at bottom

3. **Data collection**:
   - Professor downloads CSV export manually
   - Imports into local spreadsheet for grading

4. **Grading** (2–5 hours per assignment):
   - Professor manually reviews each submission
   - Runs code locally if needed
   - Assigns points based on rubric
   - Enters grades into Blackboard

5. **Feedback delivery**:
   - Feedback entered in Blackboard (delayed)
   - Students receive email notification

### 6.3 Current State Strengths to Preserve

- **Instant feedback during practice:** Green/red visual cues motivate students
- **Easy content authoring:** Professors can write Rmd files with minimal training
- **Clean UI:** Current Netlify pages are simple and functional
- **Iteration speed:** Professors can update content quickly

### 6.4 Current State Gaps and Pain Points

| Gap | Severity | Impact |
|---|---|---|
| **Inconsistent grading** | Critical | Rubrics drift; students perceive unfairness; takes 24–72 hours |
| **No auto-grading** | Critical | Professor manual workload is high; feedback is delayed |
| **No student support during practice** | High | Students stuck; frustrated; passive learning; don't seek help efficiently |
| **No audit trail** | High | Grade disputes hard to resolve; no evidence of override reasons |
| **Fragmented exam workflow** | High | Lockdown browser separate from learning platform; manual post-exam grading |
| **No multi-course management** | Medium | Professors manage each course manually; inefficient at scale |
| **No plagiarism/integrity checks** | Medium | Cheating not detected; code similarity not tracked |
| **No analytics** | Medium | Professor can't identify which concepts students struggle with |
| **Mobile unfriendly** | Medium | Students on tablets/phones have poor experience |

---

## 7. Future State Vision

### 7.1 Core Value Proposition

The unified platform will deliver:

1. **For Students:**
   - Integrated IDE for practice, homework, and exams in one place
   - AI-powered assistant that provides hints and guidance (not answers) when stuck
   - Instant feedback on practice code; delayed feedback on graded work (per professor choice)
   - Mobile-friendly experience to code anytime, anywhere
   - Clear rubric alignment; visible path to improve grade

2. **For Professors:**
   - Easy content authoring via form builder + markdown hybrid
   - Configurable rubrics with deterministic + AI-assisted grading
   - One-click course setup with template library
   - Auto-grading with human review/override workflow
   - Dashboard showing grading status, student progress, and common errors
   - Built-in appeal handling and audit trails

3. **For Institution:**
   - Scalable platform supporting many courses and professors
   - FERPA-compliant data governance and US-only hosting
   - Integration hooks for future LMS/SIS connections
   - Cost-efficient operations ($0–$50/month pilot; scales with usage post-pilot)

### 7.2 Future State Workflows

#### **Workflow 1: Professor Creates a Course**

```
1. Professor logs in → creates course
2. Professor chooses template (intro Python, intermediate R, etc.)
3. System pre-populates structure (weeks, topics, assignment slots)
4. Professor customizes:
   - Course name, description, syllabus
   - Rubric (points per category, definitions, examples)
   - Late submission policy, resubmission rules, appeal process
5. Professor invites students (or provides enrollment code)
6. System sends welcome email to students with login link
```

**Duration:** 30 min (template); 2–3 hours (full customization)

#### **Workflow 2: Student Learns and Practices**

```
1. Student logs in → navigates to course
2. Student reads lesson content (conceptual + code examples)
3. Student attempts practice question:
   a. Views question, starter code, and rubric
   b. Writes code in IDE
   c. Clicks "Run Tests" → instant feedback on deterministic checks (green/red)
   d. If stuck, clicks "Get Hint" → AI provides conceptual/step-by-step guidance (no answer)
   e. Iterates until confident
4. Student clicks "Mark as Done" (tracks completion, no grade)
5. System logs interactions (time, attempts, hints used) for analytics
```

**Duration:** 10–20 min per question

#### **Workflow 3: Student Submits Homework**

```
1. Professor creates homework assignment (5 questions, 2-week deadline)
2. System publishes to students
3. Student submits code before deadline (one submission attempt by default)
4. System auto-grades:
   a. Runs deterministic test cases (50% weight)
   b. AI rubric scorer evaluates code quality, style (50% weight)
   c. Calculates combined score + confidence
5. If confidence < threshold:
   a. Routes to TA/professor for manual review
   b. Shows "In Review" status to student
6. If confidence high:
   a. Stores provisional score
   b. Waits for professor batch-approval (e.g., daily review window)
7. Professor reviews dashboard:
   a. Approves auto-grades with one click
   b. Manually adjusts any low-confidence or disputed grades (reason + audit trail)
   c. Releases all grades at once
8. Student receives notification + can view feedback and rubric alignment
9. Student can appeal if disagreeing with grade (routes to professor)
```

**Duration:** <2 min auto-grade; <10 min manual review per student; 4 hours typical release window

#### **Workflow 4: Professor Administers an Exam**

```
1. Professor creates exam (10 questions, 2-hour time limit, lockdown settings)
2. Professor configures:
   - Time limit + hard stop
   - No hints during exam
   - Single submission attempt
   - Randomized question order
   - Auto-submit if time expires
   - Delayed score release until professor approves
3. Professor schedules exam start/end times
4. System sends students reminder email + in-app notification
5. Student joins exam at start time:
   a. System locks browser mode (basic controls only)
   b. Student sees time counter + cannot pause
   c. Student answers questions (code submissions within exam interface)
   d. Submit button appears only at end of time window or manually
6. At exam end:
   a. System auto-grades all submissions immediately
   b. Routes low-confidence to TA/professor for review
   c. Shows "Pending" to students
7. Professor reviews:
   a. Approves auto-grades and manual adjustments for low-confidence
   b. Releases all grades at once (students notified)
   c. Can publish answer key and feedback
```

**Duration:** Exam is 2 hours; grading + review is 2–4 hours total

#### **Workflow 5: Student Gets Feedback and Appeals**

```
1. Professor releases grades for homework/exam
2. Student notified via email + in-app
3. Student views:
   - Final score and rubric breakdown
   - Auto-grader's feedback (e.g., "Failed test case #3: expected X, got Y")
   - TA/professor comments (if any)
4. If student disagrees:
   a. Student clicks "Appeal Grade"
   b. Provides reason + evidence (e.g., re-uploaded code snippet)
   c. Routes to professor
5. Professor reviews appeal:
   a. Re-runs auto-grader with new evidence (if applicable)
   b. Can manually adjust grade with reason
   c. Responds to student (decision + explanation)
6. Appeal resolved; student notified
```

**Duration:** Appeal review is 15–30 min per dispute

### 7.3 Course-Level Customization (Professor Controls)

Professors can configure per course:

- **Grading rubric:** Custom categories, weights, points (deterministic + AI-assisted ratio)
- **Late submission policy:** Auto-reject, accept with penalty (% per day), or accept with override
- **Resubmission policy:** No resubmit, one resubmit, multiple until deadline
- **Feedback timing:** Immediate (practice), delayed (after professor review), or hidden until release date
- **Appeal process:** Allow/disallow, required reason, max appeal window
- **Exam controls:** Lockdown, hints, attempts, time limit, randomization
- **AI tutor availability:** Enabled during practice, disabled during exams, disabled for advanced courses (optional)
- **Class size tiers:** Beginner (no advanced concepts), intermediate, advanced
- **Language selection:** (v1 Python + R; SQL deferred)

---

## 8. Scope Definition: v1 MVP and Deferred Items

### 8.1 v1 MVP Scope (Pilot Ready, Fall 2026)

**Mandatory Capabilities (Go-Live Requirements):**

| Capability | User Story | v1 Approach | Deferral Reason |
|---|---|---|---|
| **Course Management** | Prof creates/edits course, manages students | Form-based UI + CSV bulk import | Complete |
| **Content Authoring** | Prof creates lessons, assignments, exams | Form builder + Markdown editor hybrid | Complete |
| **Coding IDE** | Student writes/runs code in browser | Python + R backend execution; syntax highlighting; basic debugger | Complete for Python/R |
| **Practice Mode** | Student learns + practices with instant feedback | Green/red test feedback; deterministic test cases only | Soft deferrals: no AI tutor complexity |
| **Homework Engine** | Prof creates assignments; student submits code | Submission tracking; deadline enforcement; resubmission control | Complete |
| **Exam Engine** | Prof creates exam; student takes timed exam | Lockdown browser controls; time limit; single attempt; auto-submit | Complete |
| **Auto-Grading Engine** | System grades submissions automatically | Deterministic test-case grading (primary); hybrid rubric/AI scoring (secondary, low-confidence only) | Complete; SQL deferred |
| **Human-in-the-Loop** | TA/prof reviews/approves/overrides grades | Dashboard showing pending grades; override with reason + audit trail | Complete |
| **Feedback + Release** | Prof configures feedback timing; releases grades | Delayed release (professor approval required); in-app + email notification | Complete |
| **AI Tutor** | Student gets hints when stuck in practice mode | Conceptual hints + step-by-step guidance (no code answers); disabled in exams; grounded in course material | Complete for practice |
| **Basic Dashboard** | Prof sees course overview; student sees progress | Professor: submissions pending, grading status, completion %; Student: grades, feedback, progress | Complete |
| **RBAC + Admin** | Admins provision users; enforce permissions | Local auth (email/password + verification); role-based access control | Complete |
| **Audit Logging** | All grading decisions logged for governance | Immutable logs: auth events, grade changes, overrides, appeals | Complete |

**Total v1 Feature Count:** 12 major features

**Supported Languages (v1):** Python, R  
**Unsupported in v1:** SQL (deferred to post-pilot)

### 8.2 Explicitly Deferred (Post-Pilot Roadmap)

| Capability | Target Release | Reason |
|---|---|---|
| **SQL auto-grading** | 2027 Q1 | Complexity; lower initial demand; focus Python/R first |
| **Native mobile app** | 2027 Q2 | Mobile web sufficient for pilot; native later if adoption justifies ROI |
| **Deep LMS/SIS integration** | 2027 Q1 | Manual CSV sufficient for pilot; real-time sync post-pilot |
| **Advanced analytics/BI** | 2027 Q2 | Dashboard sufficient; BI layer deferred |
| **Multi-university tenancy** | 2027 Q1 | Single institution focus for pilot; multi-tenant architecture later |
| **Advanced proctoring/anti-cheat** | 2027 Q2 | Basic integrity controls sufficient; advanced tech later |
| **Multi-region deployment** | 2027 Q3 | US-only hosting for pilot; global expansion post-pilot |
| **Advanced plagiarism detection** | 2027 Q1 | Code similarity checks deferred; basic submission history only |
| **Department admin dashboards** | 2027 Q2 | Professor-level dashboards sufficient; institutional view later |
| **Collaborative authoring** | 2027 Q2 | Single-professor ownership for v1 |

---

## 9. Detailed Functional Requirements (v1)

### 9.1 Course Management

| Requirement | Description | Priority |
|---|---|---|
| **FR-101: Create Course** | Professor can create a new course with name, code, term, description, and optional template selection | P0 |
| **FR-102: Edit Course Details** | Professor can edit course info after creation | P0 |
| **FR-103: Manage Enrollment** | Professor can add students individually or via CSV bulk import (email, ZID, name) | P0 |
| **FR-104: Enroll via Code** | Students can self-enroll using course code provided by professor | P1 |
| **FR-105: Course Lifecycle** | Courses have states: draft → active → archived; state restrictions apply | P0 |
| **FR-106: Copy Course** | Professor can copy course from prior term, including content + rubrics | P1 |
| **FR-107: Manage Course Access** | Professor can manage TA roles, granting specific permissions | P0 |

### 9.2 Content Authoring

| Requirement | Description | Priority |
|---|---|---|
| **FR-201: Create Assignment** | Professor creates assignment with title, description, questions, points, deadline | P0 |
| **FR-202: Create Exam** | Professor creates exam with title, questions, time limit, lockdown settings | P0 |
| **FR-203: Create Lesson** | Professor creates conceptual lesson (text + code examples, no grading) | P1 |
| **FR-204: Question Types** | Support: free-form code, multiple-choice, fill-in-the-blank | P0 |
| **FR-205: Question Templates** | Library of pre-built question templates with parameterizable slots | P1 |
| **FR-206: Starter Code** | Each question can include starter code (Python/R) | P0 |
| **FR-207: Test Cases** | Professor uploads deterministic test cases (inputs + expected outputs) | P0 |
| **FR-208: Rubric Definition** | Professor defines rubric categories, weights, point values, AI grading hints | P0 |
| **FR-209: Content Preview** | Professor can preview assignment/exam as student sees it | P1 |
| **FR-210: Markdown + Form Editor** | Hybrid: form-based UI for basic fields, markdown editor for rich text | P0 |

### 9.3 Coding IDE

| Requirement | Description | Priority |
|---|---|---|
| **FR-301: Python Execution** | Students can write Python code; click "Run" to execute on backend; see output + test results | P0 |
| **FR-302: R Execution** | Students can write R code; click "Run"; see output + test results | P0 |
| **FR-303: Code Editor Features** | Syntax highlighting, line numbers, copy/paste, clear/reset, font size controls | P0 |
| **FR-304: Starter Code** | IDE auto-populates with professor-defined starter code | P0 |
| **FR-305: Test Output Display** | Show test results: passed tests (green), failed tests (red), error messages | P0 |
| **FR-306: Execution Timeout** | Prevent infinite loops: code execution times out after 30 sec | P0 |
| **FR-307: Error Messages** | Display clear error messages to students (syntax, runtime, test failures) | P0 |
| **FR-308: Reset Code** | Button to reset to starter code or blank | P0 |

### 9.4 Practice Mode

| Requirement | Description | Priority |
|---|---|---|
| **FR-401: Practice Instant Feedback** | Student codes in practice question; deterministic tests run immediately; green/red display | P0 |
| **FR-402: Multiple Attempts** | Practice questions allow unlimited attempts | P0 |
| **FR-403: Hints (AI-Assisted)** | "Get Hint" button provides conceptual or step-by-step guidance (not code) | P0 |
| **FR-404: Hint Grounding** | Hints reference course material / lecture slides where possible | P1 |
| **FR-405: Hint Rate Limiting** | Students can request max 3 hints per question | P1 |
| **FR-406: Practice Progress Tracking** | System tracks practice completion, time spent, attempts, hints used | P1 |
| **FR-407: Learn Content** | Student can view lesson content alongside practice | P1 |

### 9.5 Homework Engine

| Requirement | Description | Priority |
|---|---|---|
| **FR-501: Homework Publishing** | Professor publishes assignment; system shows to enrolled students on available date | P0 |
| **FR-502: Homework Deadline** | Submissions accepted until deadline; late submissions auto-rejected or accepted per professor policy | P0 |
| **FR-503: Submission Status** | Display to student: not started, in progress, submitted, graded, feedback released | P0 |
| **FR-504: Single/Multiple Submissions** | Professor can configure: allow 1 submission or multiple until deadline | P0 |
| **FR-505: Resubmission After Grading** | After grade is released, professor can allow optional resubmission for improvement | P1 |
| **FR-506: Submission History** | System keeps immutable record of all submission attempts with timestamps | P0 |

### 9.6 Exam Engine

| Requirement | Description | Priority |
|---|---|---|
| **FR-601: Exam Publishing** | Professor publishes exam; system shows to students at start time | P0 |
| **FR-602: Exam Time Limit** | Exam has fixed time limit (e.g., 2 hours); countdown timer displayed; auto-submit at expiry | P0 |
| **FR-603: Lockdown Browser** | Basic lockdown controls: disable tab switching, other windows, keyboard shortcuts (basic enforcement) | P0 |
| **FR-604: Single Attempt** | Students get one submission attempt during exam window | P0 |
| **FR-605: No Hints in Exams** | AI hints disabled during exams | P0 |
| **FR-606: Randomized Questions** | Professor can enable question order randomization per student | P1 |
| **FR-607: Exam Boundaries** | Exam not accessible outside professor-defined start/end times | P0 |
| **FR-608: Auto-Submit** | At time expiry, in-progress work auto-submitted (no student action needed) | P0 |

### 9.7 Auto-Grading Engine

| Requirement | Description | Priority |
|---|---|---|
| **FR-701: Deterministic Test-Case Grading** | System runs test cases against submission; outputs binary pass/fail per test | P0 |
| **FR-702: Test Weighting** | Professor can assign point weight to each test or test group | P1 |
| **FR-703: Rubric-Based AI Scoring** | System uses rubric + submission code to score code quality, style, correctness (AI-assisted) | P0 |
| **FR-704: Confidence Scoring** | Auto-grading returns confidence score (0–100) for each submission | P0 |
| **FR-705: Low-Confidence Routing** | Submissions with confidence < threshold route to TA/professor for manual review | P0 |
| **FR-706: Retry Logic** | If grading fails on first attempt, system retries with alternate strategy | P1 |
| **FR-707: Grading Audit Log** | Immutable record: test results, AI rationale, confidence, any manual overrides | P0 |
| **FR-708: Partial Credit** | System can award partial credit for partial test passes or rubric categories | P0 |

### 9.8 Human-in-the-Loop (HITL)

| Requirement | Description | Priority |
|---|---|---|
| **FR-801: Grading Dashboard** | TA/professor sees list of pending grades (not auto-approved, low confidence, or needing review) | P0 |
| **FR-802: Bulk Approval** | TA/professor can approve auto-grades for a whole assignment with one click | P1 |
| **FR-803: Manual Grade Override** | TA/professor can manually change auto-grade with mandatory reason + audit trail | P0 |
| **FR-804: Override Reason Tracking** | System logs: who, when, old grade, new grade, reason provided | P0 |
| **FR-805: Rubric Adjudication** | When overriding, TA/professor can adjust which rubric categories to change | P1 |
| **FR-806: Grade Finalization** | Once professor approves/adjusts all grades for assignment, system releases to students | P0 |
| **FR-807: Grade Release Notification** | Students notified (email + in-app) when grades are released | P0 |

### 9.9 Feedback and Appeals

| Requirement | Description | Priority |
|---|---|---|
| **FR-901: Feedback Delivery** | System sends feedback to student after grade release (auto-generated + manual notes) | P0 |
| **FR-902: Rubric Visibility** | Student can see rubric breakdown: which categories earned points, which didn't | P0 |
| **FR-903: Appeal Submission** | Student can appeal grade with reason + optional re-uploaded evidence | P0 |
| **FR-904: Appeal Tracking** | System tracks: appeal submitted, under review, resolved, with audit trail | P0 |
| **FR-905: Appeal Resolution** | Professor reviews appeal, can adjust grade with reason or deny | P0 |
| **FR-906: Appeal SLA** | Appeals should be resolved within 5 business days (not hard SLA for v1) | P2 |

### 9.10 AI Tutor (Copilot)

| Requirement | Description | Priority |
|---|---|---|
| **FR-1001: Hint Request** | Student clicks "Get Hint" during practice; system provides guidance | P0 |
| **FR-1002: Conceptual Hints** | Hints explain concepts without revealing code answers | P0 |
| **FR-1003: Step-by-Step Guidance** | Hints can provide algorithm/approach (pseudocode, not code) | P0 |
| **FR-1004: Code Debugging** | For syntax/runtime errors, AI suggests debugging strategies (not fix code) | P0 |
| **FR-1005: Course Material Grounding** | Hints reference lecture slides, course materials where applicable | P1 |
| **FR-1006: Disabled in Exams** | AI hints completely disabled during exam window | P0 |
| **FR-1007: Cost Control** | Per-student token quotas; per-course monthly budget caps; fallback to deterministic hints if exceeded | P0 |
| **FR-1008: Response Logging** | All AI responses logged for audit + quality evaluation | P0 |
| **FR-1009: Harmful Response Escalation** | If AI response is detected as incorrect/harmful, route to professor for review | P1 |
| **FR-1010: Transparency Notice** | In-product notice explaining AI tutor purpose, limitations, transparency | P0 |

### 9.11 Dashboards and Reporting

| Requirement | Description | Priority |
|---|---|---|
| **FR-1101: Professor Course Dashboard** | Overview: student count, submissions pending, grading status, completion %, common errors | P0 |
| **FR-1102: Professor Grading Queue** | List of submissions pending auto-approval/review; filter by status, student, assignment | P0 |
| **FR-1103: Student Progress Dashboard** | Student sees: grades to date, feedback received, appeals pending, learning progress | P0 |
| **FR-1104: Operational Dashboard** | System health: grading queue depth, failed jobs, uptime, AI token usage | P1 |
| **FR-1105: Grades CSV Export** | Professor can export grades for a course/assignment as CSV for Blackboard sync | P0 |
| **FR-1106: Appeal Report** | Professor can export appeals submitted, resolved, overturned | P1 |
| **FR-1107: Engagement Metrics** | Submissions per day, time-to-completion distribution, hint request frequency | P1 |

### 9.12 Authentication and Access Control

| Requirement | Description | Priority |
|---|---|---|
| **FR-1201: Local Account Registration** | Student/professor creates account with email + password | P0 |
| **FR-1202: Email Verification** | Mandatory email verification link on signup | P0 |
| **FR-1203: Password Strength** | Minimum complexity requirements; breach-password checks (e.g., haveibeenpwned) | P0 |
| **FR-1204: MFA** | Mandatory for admins; optional for users (not required for v1 but infrastructure ready) | P1 |
| **FR-1205: Session Timeout** | Auto-logout after 30 min of inactivity; re-auth required for sensitive actions (grading) | P0 |
| **FR-1206: Role-Based Access Control (RBAC)** | All endpoints enforce role permissions; no unauthorized access to other users' data | P0 |
| **FR-1207: Course-Level Permissions** | TAs granted permissions only for courses professor assigns | P0 |
| **FR-1208: Account Lockout** | After 5 failed login attempts, lock account for 15 min; notify user | P1 |

### 9.13 Audit Logging and Governance

| Requirement | Description | Priority |
|---|---|---|
| **FR-1301: Audit Log Creation** | Immutable logs for: login, role grant, grade changes, overrides, appeals, config changes | P0 |
| **FR-1302: Audit Log Fields** | Each log entry: timestamp, user, action, object (student/assignment), before/after values, reason (if override) | P0 |
| **FR-1303: Audit Log Access** | Only admins and course professors can view course audit logs | P0 |
| **FR-1304: Non-Repudiation** | Logs cannot be deleted or modified once created | P0 |
| **FR-1305: Data Retention** | Logs retained per institution policy (default 3 years, configurable) | P0 |
| **FR-1306: Export Audit Logs** | Admins/professors can export logs as CSV for compliance review | P1 |

---

## 10. Non-Functional Requirements

### 10.1 Performance

| Requirement | Target | Rationale |
|---|---|---|
| **Page Load Time** | ≤ 3 sec (p95) | Student experience; device agnostic |
| **Code Execution Response** | ≤ 5 sec (p95) for simple tasks | Instant feedback loop; prevents student frustration |
| **Auto-Grading Latency** | ≤ 10 min (p95) queued, all grading complete < 10 min end-to-end | Feedback within class session or same day |
| **Dashboard Load** | ≤ 4 sec (p95) | Professor monitoring during exams |
| **Notification Delivery** | ≤ 2 min (p95) | Timely alerts for grade release, submissions |
| **Search/Filter Response** | ≤ 1 sec (p95) | Dashboard usability |

### 10.2 Scalability and Concurrency

| Requirement | Target | Rationale |
|---|---|---|
| **Peak Concurrent Users** | ≥ 100 during pilot (2 classes, ~75 students + professors/TAs) | Pilot target; scales with more courses |
| **Grading Queue Throughput** | ≥ 10 submissions/sec | Handle batch submissions during deadline approach |
| **Horizontal Scaling** | Stateless services (allow multi-instance deployment) | Future cost efficiency; reliability |
| **Database Connections** | Pool-based connection management; auto-scaling | Prevent connection exhaustion |

### 10.3 Reliability and Availability

| Requirement | Target | Rationale |
|---|---|---|
| **Uptime (Overall)** | 99.0% baseline | Best-effort pilot reliability |
| **Uptime (Exam Windows)** | 99.9% target (see open risk below) | Exam window is non-negotiable; contradiction noted |
| **Mean Time Between Failures (MTBF)** | No target for v1 (best-effort) | Pilot learning phase |
| **Auto-Grading Success Rate** | ≥ 99% (failed jobs retry and escalate) | Rare failures with automatic recovery + human escalation |
| **Data Durability** | Replicated storage; backups daily | Prevent data loss |

**Open Risk:** Exam-window reliability target (99.9%) conflicts with best-effort support model. Resolution needed before SRE planning.

### 10.4 Disaster Recovery and Business Continuity

| Requirement | Target | Rationale |
|---|---|---|
| **Recovery Time Objective (RTO)** | Best-effort pilot (no formal SLA) | Operational learning phase |
| **Recovery Point Objective (RPO)** | Daily backups; < 24 hours of data loss acceptable for pilot | Mitigates corruption; recent backups available |
| **Backup Frequency** | Daily automated backups; stored geographically separate | Defend against single-region failure |
| **Incident Response** | Best-effort during business hours; critical exam incidents escalate immediately | Pilot does not require 24/7 support |

### 10.5 Observability and Monitoring

| Requirement | Description | Priority |
|---|---|---|
| **Centralized Logging** | All services log to central store; searchable by time/service/error | P0 |
| **Metrics Collection** | Prometheus-style metrics: request latency, error rates, queue depth, token usage | P0 |
| **Distributed Tracing** | Trace requests end-to-end (optional for v1, can be added post-pilot) | P2 |
| **Alerting** | Alerts on: high error rate, queue delay > 15 min, low disk space, failed backup | P0 |
| **Dashboard Visualization** | Operational dashboard showing system health, grading queue, AI usage | P1 |

### 10.6 Security and Data Protection

| Requirement | Description | Rationale |
|---|---|---|
| **Encryption in Transit** | TLS 1.3 for all external communication | Protect against eavesdropping |
| **Encryption at Rest** | Deferred for pilot; transit-only encryption accepted as pilot risk | Focus resources on functionality; revisit post-pilot |
| **Secrets Management** | Managed secret store only (no hardcoded secrets, no environment variables for sensitive data) | Defend against accidental exposure |
| **Least-Privilege Access** | RBAC enforced; users only access own course data; admins use separate escalation process | Data isolation; prevent unauthorized access |
| **Audit Logging** | Immutable logs of all privileged actions | Compliance; forensics; dispute resolution |

### 10.7 Usability and Accessibility

| Requirement | Description | Rationale |
|---|---|---|
| **Keyboard Navigation** | All core flows accessible via keyboard (no mouse required) | Accessibility; power users efficiency |
| **Screen Reader Compatibility** | Labels, ARIA attributes, semantic HTML for core controls | Support visually impaired users |
| **Color Contrast** | WCAG AA color contrast (4.5:1) for text | Readability for low-vision users |
| **Accessible Error Messages** | Clear, non-color-only error feedback; suggested fixes | Usability for all users |
| **Text Resizing** | Page layout remains functional when text is enlarged | Accessibility; low-vision support |
| **Mobile Responsiveness** | Full mobile web coding IDE + submissions in v1 (not native app) | Anytime/anywhere coding |
| **Intuitive Navigation** | Information architecture supports quick task completion | Reduce learning curve |

### 10.8 Supportability and Maintainability

| Requirement | Description | Rationale |
|---|---|---|
| **Modular Architecture** | Decoupled services (auth, grading, IDE, dashboard); plugin-like grading adapters | Enable independent scaling, testing, deployment |
| **Config-Driven Rubrics** | Rubrics defined as data, not hardcoded logic | Allow professor customization without code changes |
| **Test Coverage** | Unit + integration tests for critical paths (grading, RBAC, audit logging) | Reduce regression risk; confidence in changes |
| **Documentation** | API docs, deployment runbook, troubleshooting guide | Support operations and handoff |
| **Logging Standards** | Consistent log format, correlation IDs for request tracing | Faster incident diagnosis |

### 10.9 Localization

| Requirement | Description | Rationale |
|---|---|---|
| **Language Support** | English only in v1 | Focus on US university pilot; localization post-pilot |
| **Internationalization Ready** | Code structured to support future translations (i18n framework) | Enable quick localization post-pilot without rewrites |

---

## 11. Business Rules and Policies

### 11.1 Grading Rules

| Rule | Specification |
|---|---|
| **Auto-Grading Baseline** | Deterministic test-case matching (primary); rubric/AI scoring (secondary, for low-confidence) |
| **Confidence Threshold** | Auto-grades with confidence ≥ 85% approved automatically; < 85% route to human review |
| **Partial Credit** | Partial credit awarded for test groups; configurable by professor |
| **Late Submission Policy** | Configurable per course: auto-reject, accept with penalty, or accept with override |
| **Grade Override Governance** | Professor/TA can override with mandatory reason; audit trail immutable |
| **Grade Release Timing** | Delayed (professor approval required); cannot release until all grades reviewed |
| **Appeal Resolution** | Student can appeal; professor decides within 5 business days (best-effort target); final decision binding |

### 11.2 Academic Integrity Policies

| Policy | Specification |
|---|---|
| **Exam Lockdown** | Basic browser lockdown enforced; no external tools during exam |
| **Single Submission** | Exams allow one submission attempt (configurable, but single is default) |
| **Time Enforcement** | Hard stop at exam end time; auto-submit in-progress work |
| **Plagiarism Awareness** | Note to students on academic honesty; detection deferred to post-pilot |
| **Honor Statement** | Student certifies their own work before exam submission |
| **Data Retention** | All submissions retained for dispute resolution / academic integrity review |

### 11.3 Data and Privacy Policies

| Policy | Specification |
|---|---|
| **FERPA Compliance** | Student educational records treated as confidential; access restricted to authorized users |
| **Data Ownership** | Professor owns course content/grades; platform team owns platform/telemetry |
| **Data Residency** | US-only hosting for pilot; no international data movement |
| **Retention** | Default 3 years; institution can configure at onboarding |
| **Student Data Export** | Students can export their own data (submissions, grades, feedback) on request |
| **Deletion Policy** | Soft-delete by professor/TA; hard-delete admin-only; audit trail retained |
| **Pseudonymization** | Analytics can use student IDs instead of names where feasible |

### 11.4 Support and Escalation Policies

| Policy | Specification |
|---|---|
| **Platform Support Owner** | Venkata/product team handle: bugs, downtime, authentication issues, grading system failures |
| **Academic Support Owner** | Professor/TA handle: grading disputes, appeal decisions, course content issues, academic integrity concerns |
| **Escalation Path** | Routine issues: email/ticket → Venkata; Exam-critical issues: immediate Slack/call |
| **Support Hours** | Best-effort during business hours (pilot phase); no guaranteed 24/7 |
| **Incident Severity** | Critical (exam blocked, all users affected): immediate response; High (some users affected): within 2 hours; Medium/Low: within 24 hours |

---

## 12. Integration and API Architecture

### 12.1 v1 Integration Scope

**v1 Strategy:** No external integrations; manual CSV workflows only.

| Integration | v1 | Post-Pilot |
|---|---|---|
| **LMS (Blackboard/Canvas)** | CSV export for grade sync | Real-time bi-directional sync |
| **University SSO** | Local accounts + optional SSO support (deferred) | University AD/LDAP integration |
| **SIS (Student Information System)** | CSV bulk import of roster | Real-time enrollment sync |
| **Email Provider** | Platform-native email (basic) | Mailgun/SendGrid for scale |
| **Cloud Storage** | Local file storage | S3/GCS for backups + CDN |
| **AI/LLM Services** | Single provider (TBD: OpenAI/Anthropic/local) | Multi-provider with fallback |

### 12.2 Internal API Design (for v1)

| API Resource | Endpoint | Purpose | Auth |
|---|---|---|---|
| **Authentication** | `POST /api/auth/register`, `POST /api/auth/login` | User signup/login | Public (rate-limited) |
| **Courses** | `GET/POST /api/courses` | List/create courses | Bearer token (professor+) |
| **Assignments** | `GET/POST /api/courses/{id}/assignments` | Manage assignments | Bearer token (professor+) |
| **Submissions** | `POST /api/assignments/{id}/submit`, `GET /api/submissions` | Submit code; view status | Bearer token (student+) |
| **Grading** | `POST /api/submissions/{id}/grade`, `GET /api/grading/pending` | Auto-grade + human review | Bearer token (professor/TA+) |
| **Audit Logs** | `GET /api/courses/{id}/audit-logs` | Retrieve audit trail | Bearer token (professor/admin+) |

**Note:** All APIs use JWT authentication with 30-minute expiry and refresh tokens.

### 12.3 CSV Import/Export Formats

**Roster Import Format:**
```
email, zid, name, role
student1@university.edu, 12345678, Jane Doe, student
student2@university.edu, 87654321, John Smith, student
ta@university.edu, 99999999, Sam Brown, ta
```

**Grades Export Format:**
```
email, assignment, score, max_points, feedback
student1@university.edu, HW1, 90, 100, "Excellent work"
student2@university.edu, HW1, 75, 100, "Missing test case #3"
```

---

## 13. Security, Compliance, and Governance Architecture

### 13.1 Authentication and Authorization

| Control | Specification |
|---|---|
| **Primary Method** | Email + password with verification link (v1) |
| **Password Policy** | Min 12 chars, uppercase, lowercase, digit, special char; breach checks |
| **MFA** | Mandatory for platform admins; optional for regular users |
| **Session Timeout** | 30 min inactivity; re-auth for sensitive actions (grading, overrides) |
| **Account Lockout** | 5 failed attempts → 15 min lockout; notify user |
| **Role-Based Access Control** | Platform admin → professor → TA → student; course-level permissions enforced |

### 13.2 Data Protection

| Control | Specification |
|---|---|
| **Encryption in Transit** | TLS 1.3 for all external connections | 
| **Encryption at Rest** | Deferred for v1 (accepted risk); transit-only encryption for pilot |
| **Secrets Management** | HashiCorp Vault or AWS Secrets Manager; no hardcoded or environment variable secrets |
| **Data Minimization** | Collect only necessary student info (email, name, ZID); avoid SSN, DOB unless required |
| **Pseudonymization** | Use internal IDs in analytics; names not visible in operational logs |

### 13.3 Audit and Compliance

| Control | Specification |
|---|---|
| **Audit Logging** | Immutable logs for: auth, role changes, grade modifications, overrides, appeals, config changes |
| **Audit Log Retention** | 3 years default; configurable per institution at onboarding |
| **Non-Repudiation** | All actions tied to user identity; timestamps immutable; no bulk deletion |
| **FERPA Alignment** | Student education records treated as confidential; access logged; minimal sharing |
| **Data Residency** | US-only hosting for pilot; no international data transfers |
| **Incident Reporting** | Notify impacted users + institution contact within 24 hours of security incident |

### 13.4 Governance Gaps and Risks (Marked for Review)

| Gap | Mitigation | Owner |
|---|---|---|
| **Encryption at Rest** | Accepted pilot risk; revisit post-pilot if expansion planned | Venkata |
| **Multi-Operator Redundancy** | Single ops owner (Venkata) is continuity risk; document runbook and consider backup | Venkata + Biagio |
| **Formal SRE Model** | Best-effort support conflicts with exam-window reliability targets; needs resolution | Venkata + Biagio |
| **Legal/Privacy Review** | No formal legal review yet; recommend before production expansion | Biagio (institutional counsel) |

---

## 14. Deployment and Operations

### 14.1 Environments

| Environment | Purpose | Data | Deployment Frequency |
|---|---|---|---|
| **Development (Dev)** | Engineering builds / local testing | Synthetic test data | Continuous |
| **Production (Prod)** | Live pilot (2 classes, ~75 students) | Real student data (US-only) | Bi-weekly (freeze windows around exams) |

**Note:** No staging environment for v1 (defer post-pilot if scaling).

### 14.2 Release Strategy

| Aspect | Policy |
|---|---|
| **Release Frequency** | Bi-weekly on Thursdays (unless critical fix needed) |
| **Freeze Windows** | No releases within 48 hours of scheduled exams; coordinate with professor |
| **Rollback Capability** | Immediate rollback for critical defects; application changes (stateless); database migrations require approval |
| **Approval Gate** | Venkata approves technical readiness; Biagio approves no academic impact |
| **Deployment Time** | Target < 5 min for stateless services |

### 14.3 Infrastructure and Hosting

| Component | Choice | Rationale |
|---|---|---|
| **Cloud Provider** | AWS or Google Cloud (TBD; both free-tier eligible for pilot) | Cost-efficient; reliable; strong free tier |
| **Container Orchestration** | Docker + basic container registry (not k8s for v1) | Simplicity; sufficient for ~100 concurrent users |
| **Database** | PostgreSQL (open-source, ACID guarantees) | FERPA-compliant, reliable, scalable |
| **Object Storage** | S3 or GCS (with backup replication) | Durable submission/backup storage |
| **Code Execution Sandbox** | Docker containers + resource limits | Safe, isolated execution for student code |
| **Monitoring Stack** | Prometheus + Grafana (open-source) | Cost-efficient observability |

### 14.4 DevSecOps Baseline

| Practice | Requirement |
|---|---|
| **Version Control** | GitHub or GitLab; all code in repo; no direct production commits |
| **Code Review** | Mandatory code review before merge; at least 1 approval |
| **Branch Protection** | Main branch protected; require passing CI + code review before merge |
| **Automated Testing** | Unit tests + integration tests in CI pipeline; min 70% coverage for critical paths |
| **Dependency Scanning** | Automated vulnerability scanning (e.g., Dependabot); alert on high-severity issues |
| **Secret Scanning** | Pre-commit hooks + CI scanning to prevent secrets in repo |
| **Infrastructure as Code** | Terraform or CloudFormation for infrastructure; version controlled; code review required |
| **Deployment Automation** | CI/CD pipeline (GitHub Actions, GitLab CI); manual approval gate for production |
| **Rollback Capability** | Scripted rollback; practiced at least monthly |

### 14.5 Operational Support Model

| Area | Owner | Escalation |
|---|---|---|
| **24/7 On-Call** | Not required for pilot; best-effort support | N/A |
| **Business Hours Support** | Venkata (9 AM–5 PM timezone TBD) | Call/urgent Slack during exams |
| **Incident Triage** | Venkata (15-min triage target) | Escalate critical to Biagio if academic impact |
| **Runbook** | Venkata (document deployment, rollback, scaling steps) | Share with Biagio as backup |
| **Status Page** | Optional (defer if manual updates acceptable) | Share status with Biagio during incidents |

---

## 15. Risks, Assumptions, and Dependencies

### 15.1 Top Risks (Prioritized)

| Risk | Severity | Likelihood | Mitigation | Owner |
|---|---|---|---|---|
| **1. Auto-Grading Accuracy Falls Short** | Critical | Medium | Start with deterministic tests (safer); hybrid AI/rubric grading for edge cases only; professor validation before release | Venkata |
| **2. Budget Overruns** | High | Medium | Set hard $50/month cap; audit costs monthly; defer AI/LLM if costs exceed limits; use open-source tools | Venkata |
| **3. Operational Support Bottleneck** | High | High | Single ops owner (Venkata) is continuity risk; document runbooks now; identify backup support option | Venkata + Biagio |
| **4. Adoption/Engagement Below Target** | High | Medium | Pilot closely with professors; iterate UX based on feedback; train students in first week | Biagio + Venkata |
| **5. Exam-Window Reliability Issues** | Critical | Medium | **Contradiction Alert:** High-availability target (99.9%) conflicts with best-effort support model. Decision needed: enforce SRE commitment OR relax uptime targets OR hybrid (strict exam windows only). | Venkata + Biagio |
| **6. AI Provider Service Outage** | Medium | Low | Select provider with high uptime; implement fallback to deterministic grading if AI fails; use local model as backup option | Venkata |
| **7. Scope Creep During Pilot** | Medium | High | Maintain strict MVP vs deferred list; use priority-ranked backlog; say "no" to new feature requests; defer to post-pilot | Venkata + Biagio |
| **8. Data Privacy/Security Incident** | High | Low | Implement FERPA baseline controls; encrypt in transit (accepted pilot risk for at-rest); do security review before scale | Venkata |

### 15.2 Key Assumptions (Must Validate)

| Assumption | Criticality | Validation Plan |
|---|---|---|
| **Professors adopt the platform quickly** | Critical | Pilot with first 2 courses; gather feedback; measure usage metrics weekly |
| **Auto-grading reaches 95% accuracy** | Critical | Build confidence model; professor validation; adjust rubrics based on discrepancies |
| **Students use mobile web effectively** | High | Track mobile vs desktop usage; gather student feedback; prioritize UX fixes |
| **Budget of $0–$50/month is sufficient** | High | Audit costs bi-weekly; identify optimization options early |
| **Deterministic test-case grading works for Python/R coding exams** | High | Design test suite carefully; professor validates test cases upfront |
| **No formal legal/compliance review blocks launch** | High | Coordinate with Biagio + institutional counsel; document FERPA alignment |
| **Venkata can solo-operate pilot successfully** | Medium | Document runbooks; identify backup support; establish escalation path to Biagio |

### 15.3 External Dependencies

| Dependency | Type | Mitigation |
|---|---|---|
| **Cloud infrastructure availability** | Technical | Select provider with 99.9%+ SLA; use multi-AZ within region |
| **AI/LLM provider availability** | Technical | Implement fallback to deterministic grading; document failover steps |
| **University network/firewall** | Operational | Coordinate with IT; ensure whitelist of platform IPs; test in advance |
| **Professor content readiness** | Schedule | Establish content deadline 2 weeks before pilot start; provide templates/examples |
| **Student enrollment data** | Data | Get roster CSV from registrar; build import/sync process; test before go-live |
| **Institutional policy approval** | Governance | Coordinate with Biagio + registrar; document FERPA alignment; get sign-off |

---

## 16. Success Metrics and Pilot Review Gates

### 16.1 Pilot Success Criteria (from Phase 1)

**Pilot Exit Gate (Target: September 2026, after 4 weeks of live use):**

| Criterion | Success Threshold | Measurement Method | Owner |
|---|---|---|---|
| **Accessibility** | Platform usable for all pilot students | User feedback survey | Biagio |
| **Enhanced Learning with Fun** | Student qualitative feedback + measurable score improvement | Post-semester survey + assignment scores | Biagio |
| **Accurate Auto-Grading** | ≥95% agreement with instructor rubric; <2% critical false positives | Audit 30+ submissions per assignment; compare to instructor grades | Venkata + Biagio |
| **Enterprise-Grade Platform** | No critical defects; uptime > 99% (exam windows); audit trail complete | System monitoring + audit log review | Venkata |

### 16.2 Key Performance Indicators (KPIs) - Provisional

| KPI | Baseline | Target | Owner |
|---|---|---|---|
| **Student Weekly Active Rate** | N/A | ≥75% of enrolled students active per week | Biagio |
| **Assignment Completion Rate** | N/A | ≥85% of students complete assignments on time | Biagio |
| **Grading Turnaround** | 24–72 hours (manual) | <10 min auto-grade; <4 hours manual review + release | Venkata |
| **System Uptime** | N/A | ≥99.0% overall; ≥99.9% during scheduled exams (see open risk) | Venkata |
| **Auto-Grading Accuracy** | N/A | ≥95%; <2% critical false positives | Venkata + Biagio |
| **Student Satisfaction** | N/A | Qualitative: willing to continue; NPS > 0 (best-effort target) | Biagio |
| **Cost Per Active Student** | N/A | ≤$50/month ÷ peak users | Venkata |
| **Support Incident Response Time** | N/A | <15 min triage; <2 hours fix for high-severity | Venkata |

### 16.3 Post-Pilot Decisions

**By September 30, 2026, conduct Pilot Review and decide:**

1. **Scale Internally:** Continue with both pilot courses; expand to additional professor/courses same institution
2. **Scale Externally:** Approach other universities; establish multi-institution pilot
3. **Pivot:** Significant changes to product/model based on feedback
4. **Sunset:** Discontinue if critical blockers cannot be resolved

**Decision Gate:** All Critical Risk items must be resolved or risk-accepted by Venkata + Biagio before scale decision.

---

## 17. Unresolved Decisions and Open Items

### 17.1 Critical Blockers (Must Resolve Before Full BRD Sign-Off)

| Item | Current State | Decision Required | Owner | Target Date |
|---|---|---|---|---|
| **Exam-Window Reliability Model** | Contradiction: 99.9% uptime target vs best-effort support | Choose: A) enforce SRE commitment, B) relax targets, or C) hybrid (strict exams only) | Venkata + Biagio | June 25, 2026 |
| **KPI Quantification** | Qualitative targets for adoption, learning impact, cost | Convert to measurable thresholds; finalize baseline measurement plan | Venkata + Biagio | June 28, 2026 |
| **Commercialization Model** | Undecided post-pilot | Choose initial model: free academic, B2B SaaS, department subscription, grant-funded | Venkata + Biagio | July 15, 2026 |
| **AI Provider Selection** | TBD | Evaluate OpenAI, Anthropic, or local model; decide based on cost/quality/availability | Venkata | July 1, 2026 |
| **Integration Failure Precedence** | Multiple options listed | Finalize ordered steps: queue-continue → manual rerun → retry backoff (or other order) | Venkata | June 28, 2026 |

### 17.2 High-Priority Items (Should Resolve Before Tech Design Freeze)

| Item | Current State | Owner | Target |
|---|---|---|---|
| **Information Architecture** | Undecided (role-based vs course-centric nav) | Venkata + Biagio | July 1, 2026 |
| **Data Retention Policy Template** | Institution configurable; default 3 years | Venkata (with Biagio input) | July 8, 2026 |
| **Operational Incident Triage Process** | Best-effort only documented | Venkata | July 1, 2026 |
| **Legal/Privacy Review** | Not yet conducted | Biagio (coordinate with institutional counsel) | July 15, 2026 |
| **Appeal SLA** | 5 business days best-effort, not binding | Venkata + Biagio (enforce or relax?) | July 8, 2026 |

### 17.3 Nice-to-Have Items (Can Defer Post-Pilot)

| Item | Reason | Post-Pilot Target |
|---|---|---|
| Encryption at rest | Not critical for pilot; revisit for scale | 2027 Q1 |
| Multi-operator redundancy | Single ops owner acceptable for pilot; add backup later | 2027 Q1 |
| Staging environment | Not needed with careful UAT | 2027 Q1 |
| Formal SRE commitments | Best-effort sufficient for pilot | 2027 Q1 |
| 24/7 support | Business hours sufficient for pilot | 2027 Q2 |

---

## 18. Next Steps and Roadmap

### 18.1 Immediate Next Steps (Week of June 19, 2026)

1. **Review and Validate BCD** (Venkata + Biagio): Ensure all requirements, assumptions, and risks are acceptable
2. **Resolve Critical Blockers** (Venkata + Biagio): Finalize exam-window reliability model, KPI thresholds, AI provider, and commercialization hypothesis
3. **Sign-Off Gate** (Venkata + Biagio): Both parties formally sign off on BCD before technical architecture design begins
4. **Initiate Technical Design** (Venkata): Begin detailed architecture, API design, database schema, and deployment planning

### 18.2 Pre-MVP Delivery Checklist (Target: Mid-July 2026)

- [ ] Architecture design review (Venkata self-review + Biagio advisory review)
- [ ] Database schema finalized and reviewed
- [ ] API contracts finalized (internal APIs for v1)
- [ ] Auto-grading engine proof-of-concept validated (accuracy test)
- [ ] Security baseline controls implemented (RBAC, audit logging, secrets)
- [ ] Dev + Prod environments provisioned and tested
- [ ] CI/CD pipeline operational
- [ ] Unit test coverage baseline established (min 70%)
- [ ] Deployment runbook documented

### 18.3 MVP Development (Target: First Week of August 2026)

- Core features: course management, IDE, homework/exam engines, auto-grading, HITL, dashboards, auth/RBAC
- UAT with pilot professors + students: 1-week validation
- Critical bug fixes (P0 only; P1+ deferred post-launch)
- Production data backup + disaster recovery tested

### 18.4 Pilot Launch and Operations (August 2026 – September 2026)

- Live launch: First week of August
- Weekly monitoring: metrics, user feedback, incident log
- Bi-weekly updates: bug fixes, feature tweaks (if critical)
- End-of-semester review: pilot success gate evaluation

### 18.5 Post-Pilot Roadmap (October 2026+)

1. **Pilot Review** (End of September): Decide scale, pivot, or sunset
2. **If Scale Decision:**
   - Multi-institutional pilot planning
   - Commercial licensing model setup
   - SQL auto-grading implementation
   - Deep LMS/SIS integration
   - Advanced analytics layer
   - Encryption at rest + security hardening
   - 24/7 support model
3. **If Pivot Decision:**
   - Iterate on critical feedback
   - Technical refactoring if needed
   - Extended timeline for next version
4. **Market Expansion** (2027):
   - Target 5–10 institution partnerships
   - Establish product + engineering team (expand from solo founder)
   - Formal commercial licensing agreements

---

## 19. Document Version History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | June 19, 2026 | Venkata + Biagio (Discovery Workshop) | Initial BCD from structured discovery phases 1–14 |
| TBD | TBD | TBD | Updates post-stakeholder review |

---

## 20. Appendices

### Appendix A: Glossary

| Term | Definition |
|---|---|
| **Auto-Grading** | System automatically scores student code submissions against test cases + rubrics |
| **Rubric** | Scoring guide defining categories, weights, and point values for an assignment |
| **Deterministic Grading** | Pass/fail based on exact test-case match (no AI) |
| **Hybrid Grading** | Combination of deterministic tests (primary) + rubric/AI scoring (secondary for confidence/edge cases) |
| **HITL** | Human-in-the-loop; human reviewer approves/adjusts auto-grades |
| **FERPA** | Family Educational Rights and Privacy Act; US federal law protecting student education records |
| **Lockdown Browser** | Limited browser mode restricting external tools, tabs, keyboard shortcuts during exam |
| **Deployment Freeze** | Period when no production releases allowed (e.g., before exam) |
| **Pilot** | Limited deployment (2 courses, ~75 students) for validation before broader launch |

### Appendix B: Reference Sample Course (Current State)

**Current Course URL:** https://python-demo.netlify.app/week1_python_basics.html

**Structure:**
- Weekly coding checkups (6 questions per week)
- Per-question starter code + test feedback (green/red)
- Submission form at bottom (email, name, ZID)
- CSV export for manual grading

**Future State Vision for Same Course:**
- Integrated IDE in unified platform
- Automatic grading with rubric customization
- Real-time progress dashboard for professor
- AI hints for students who request help
- Delayed feedback release (professor batch-approves)
- Appeal pathway if student disagrees with grade

---

## 21. Sign-Off

**This BCD represents the consolidated business, user, technical, and operational context for the AI-powered academic coding platform pilot.**

**Stakeholders:** By signing below, you acknowledge:
- Awareness of all requirements, assumptions, and risks documented herein
- Agreement on scope, MVP/deferred split, and success criteria
- Commitment to resolve critical blockers by target dates
- Readiness to proceed to technical architecture design

**Primary Owner:**
- **Venkata** (Founder, Product + Engineering Lead): _________________ Date: _______

**Academic Lead:**
- **Biagio** (Professor, Academic Lead + Pilot Partner): _________________ Date: _______

---

**Document Location:** `c:\Users\venkata\agentic_ai\project1\01_BUSINESS_CONTEXT_DOCUMENT.md`

**Next Review Date:** Post-stakeholder sign-off; then post-pilot review (September 2026)

