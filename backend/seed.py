"""
Seed script for AcademiCode development.

Run inside the api container:
  docker compose exec api python seed.py

Creates:
  - professor: prof@test.com / Test@1234567!
  - student1:  student1@test.com / Test@1234567!
  - student2:  student2@test.com / Test@1234567!
  - 1 active course with 2 published assignments (4 questions total, each with test cases)
  - Both students enrolled
"""
import asyncio
import uuid
from datetime import datetime, timezone, timedelta

from passlib.context import CryptContext
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.user import User, UserRole
from app.models.course import Course, CourseStatus, Enrollment, EnrollmentRole
from app.models.assignment import Assignment, AssignmentStatus, Question
from app.models.content import CourseTemplate

pwd = CryptContext(schemes=["argon2"])
PASSWORD = "Test@1234567!"


async def seed():
    async with AsyncSessionLocal() as db:
        # ── Users ────────────────────────────────────────────────────────────
        prof = await _upsert_user(db, "prof@test.com", "Professor Alex", UserRole.PROFESSOR)
        s1   = await _upsert_user(db, "student1@test.com", "Alice Student", UserRole.STUDENT)
        s2   = await _upsert_user(db, "student2@test.com", "Bob Student",   UserRole.STUDENT)
        await db.flush()

        # ── Course ───────────────────────────────────────────────────────────
        course = await _get_or_create_course(db, prof)
        await db.flush()

        # ── Enroll students ──────────────────────────────────────────────────
        for student in [s1, s2]:
            exists = await db.execute(
                select(Enrollment).where(Enrollment.course_id == course.id, Enrollment.user_id == student.id)
            )
            if not exists.scalar_one_or_none():
                db.add(Enrollment(course_id=course.id, user_id=student.id, role=EnrollmentRole.STUDENT))

        # ── Assignment 1: Python Basics ──────────────────────────────────────
        a1 = await _get_or_create_assignment(
            db, course.id,
            title="Lab 1 - Python Basics",
            description="Practice fundamental Python programming: reading input, arithmetic, and conditionals.",
            due_days=7,
        )
        await db.flush()

        await _add_question(db, a1.id, 0,
            title="Sum Two Numbers",
            body=(
                "Read two integers from separate lines of stdin and print their sum.\n\n"
                "Example:\nInput:\n4\n5\nOutput:\n9"
            ),
            starter_code="a = int(input())\nb = int(input())\n# print the sum\n",
            points=20,
            test_cases=[
                ("2\n3",  "5"),
                ("10\n20", "30"),
                ("0\n0",   "0"),
                ("-5\n5",  "0"),
            ],
        )

        await _add_question(db, a1.id, 1,
            title="FizzBuzz",
            body=(
                "Read an integer n from stdin.\n"
                "Print 'Fizz' if divisible by 3, 'Buzz' if divisible by 5, "
                "'FizzBuzz' if both, otherwise print n.\n\n"
                "Example:\nInput: 9\nOutput: Fizz"
            ),
            starter_code="n = int(input())\n# Your code here\n",
            points=30,
            test_cases=[
                ("3",  "Fizz"),
                ("5",  "Buzz"),
                ("15", "FizzBuzz"),
                ("7",  "7"),
            ],
        )

        # ── Assignment 2: String Operations ─────────────────────────────────
        a2 = await _get_or_create_assignment(
            db, course.id,
            title="Lab 2 - String Operations",
            description="Practice Python string manipulation: reversing strings and counting characters.",
            due_days=14,
        )
        await db.flush()

        await _add_question(db, a2.id, 0,
            title="Reverse a String",
            body=(
                "Read a string from stdin and print it reversed.\n\n"
                "Example:\nInput: hello\nOutput: olleh"
            ),
            starter_code="s = input()\n# print the reversed string\n",
            points=20,
            test_cases=[
                ("hello",   "olleh"),
                ("python",  "nohtyp"),
                ("a",       "a"),
                ("abcde",   "edcba"),
            ],
        )

        await _add_question(db, a2.id, 1,
            title="Count Vowels",
            body=(
                "Read a string from stdin and print the number of vowels (a, e, i, o, u — case insensitive).\n\n"
                "Example:\nInput: Hello\nOutput: 2"
            ),
            starter_code="s = input()\n# print count of vowels\n",
            points=30,
            test_cases=[
                ("hello",  "2"),
                ("aeiou",  "5"),
                ("Python", "1"),
                ("xyz",    "0"),
            ],
        )

        # ── Course templates ─────────────────────────────────────────────────
        await _seed_templates(db)

        await db.commit()

    print("\n✓ Seed complete!")
    print("─" * 40)
    print(f"  Professor : prof@test.com")
    print(f"  Student 1 : student1@test.com")
    print(f"  Student 2 : student2@test.com")
    print(f"  Password  : {PASSWORD}")
    print(f"  Course    : COMP1010 — {course.name}")
    print(f"  Enroll code: {course.enroll_code}")
    print("─" * 40)


async def _upsert_user(db, email: str, name: str, role: UserRole) -> User:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user:
        print(f"  (exists) {email}")
        return user
    user = User(
        id=uuid.uuid4(),
        email=email,
        name=name,
        role=role,
        hashed_password=pwd.hash(PASSWORD),
        is_active=True,
        email_verified=True,
    )
    db.add(user)
    print(f"  (created) {email}")
    return user


async def _get_or_create_course(db, prof: User) -> Course:
    result = await db.execute(select(Course).where(Course.code == "COMP1010"))
    course = result.scalar_one_or_none()
    if course:
        print(f"  (exists) Course COMP1010")
        return course
    import secrets
    course = Course(
        id=uuid.uuid4(),
        professor_id=prof.id,
        code="COMP1010",
        name="Introduction to Python Programming",
        term="2026T3",
        description="A hands-on introduction to Python programming. Covers fundamentals, data structures, and problem solving.",
        status=CourseStatus.ACTIVE,
        default_language="python",
        enroll_code=secrets.token_urlsafe(8),
        late_submission_policy="penalize",
        late_penalty_percent_per_day=10,
        resubmission_policy="best",
        appeal_window_days=7,
    )
    db.add(course)
    print(f"  (created) Course COMP1010")
    return course


async def _get_or_create_assignment(db, course_id, title, description, due_days) -> Assignment:
    result = await db.execute(select(Assignment).where(Assignment.course_id == course_id, Assignment.title == title))
    a = result.scalar_one_or_none()
    if a:
        print(f"  (exists) Assignment: {title}")
        return a
    now = datetime.now(timezone.utc)
    a = Assignment(
        id=uuid.uuid4(),
        course_id=course_id,
        title=title,
        description=description,
        status=AssignmentStatus.PUBLISHED,
        available_at=now,
        due_at=now + timedelta(days=due_days),
        max_attempts=3,
        total_points=50,
        grading_confidence_threshold=0.85,
    )
    db.add(a)
    print(f"  (created) Assignment: {title}")
    return a


async def _add_question(db, assignment_id, order_index, title, body, starter_code, points, test_cases):
    from app.models.assignment import Question, TestCase
    result = await db.execute(
        select(Question).where(Question.assignment_id == assignment_id, Question.title == title)
    )
    if result.scalar_one_or_none():
        print(f"    (exists) Question: {title}")
        return

    q = Question(
        id=uuid.uuid4(),
        assignment_id=assignment_id,
        title=title,
        body=body,
        question_type="code",
        language="python",
        starter_code=starter_code,
        points=points,
        order_index=order_index,
    )
    db.add(q)
    await db.flush()

    for i, (inp, expected) in enumerate(test_cases):
        db.add(TestCase(
            id=uuid.uuid4(),
            question_id=q.id,
            input_data=inp,
            expected_output=expected,
            is_hidden=(i >= 2),
            points=points / len(test_cases),
            order_index=i,
        ))
    print(f"    (created) Question: {title} ({len(test_cases)} test cases)")


async def _seed_templates(db):
    from sqlalchemy import select
    existing = await db.execute(select(CourseTemplate))
    if existing.scalars().all():
        print("  (exists) Templates already seeded")
        return

    templates = [
        {
            "title": "Introduction to Python",
            "description": "A beginner-friendly Python programming course covering fundamentals.",
            "subject": "Computer Science",
            "level": "beginner",
            "default_language": "python",
            "sections": [
                {"title": "Week 1: Getting Started", "description": "First programs, variables, and data types.", "lessons": [
                    {"title": "Your First Python Program", "description": "Hello World and basics.", "estimated_minutes": 20, "blocks": [
                        {"type": "markdown", "content": "## Welcome to Python!\n\nPython is a beginner-friendly language used in data science, web development, and AI.\n\n### Why Python?\n- Clean, readable syntax\n- Huge community\n- Used at Google, Netflix, NASA"},
                        {"type": "code", "content": "print('Hello, World!')\nprint('Python is awesome!')"},
                        {"type": "markdown", "content": "### Variables\nA variable stores a value. You can change it anytime."},
                        {"type": "code", "content": "name = 'Alice'\nage = 20\ngpa = 3.8\nprint(f'{name} is {age} years old with GPA {gpa}')"},
                    ]},
                    {"title": "Data Types", "description": "int, float, str, bool", "estimated_minutes": 25, "blocks": [
                        {"type": "markdown", "content": "## Python Data Types\n\n| Type | Example | Use |\n|------|---------|-----|\n| `int` | `42` | Whole numbers |\n| `float` | `3.14` | Decimals |\n| `str` | `'hello'` | Text |\n| `bool` | `True` | True/False |"},
                        {"type": "code", "content": "x = 42          # int\ny = 3.14        # float\nz = 'hello'     # str\nflag = True     # bool\n\nprint(type(x), type(y), type(z), type(flag))"},
                        {"type": "code", "content": "# Type conversion\nnum = '42'\nprint(int(num) + 1)    # 43\nprint(float(num) + 0.5) # 42.5\nprint(str(100) + ' kg') # '100 kg'"},
                    ]},
                ]},
                {"title": "Week 2: Control Flow", "description": "Decisions and repetition.", "lessons": [
                    {"title": "If Statements", "description": "Conditional logic.", "estimated_minutes": 25, "blocks": [
                        {"type": "markdown", "content": "## Making Decisions\n\n```python\nif condition:\n    # run this\nelif other:\n    # or this\nelse:\n    # fallback\n```"},
                        {"type": "code", "content": "score = 85\n\nif score >= 90:\n    grade = 'A'\nelif score >= 80:\n    grade = 'B'\nelif score >= 70:\n    grade = 'C'\nelse:\n    grade = 'F'\n\nprint(f'Score {score} → Grade {grade}')"},
                    ]},
                    {"title": "Loops", "description": "for and while loops.", "estimated_minutes": 30, "blocks": [
                        {"type": "markdown", "content": "## For Loops\n\nIterate over a sequence:"},
                        {"type": "code", "content": "fruits = ['apple', 'banana', 'cherry']\nfor fruit in fruits:\n    print(f'I like {fruit}')"},
                        {"type": "markdown", "content": "## Range\n\n`range(start, stop, step)` generates numbers:"},
                        {"type": "code", "content": "# Count to 10\nfor i in range(1, 11):\n    print(i, end=' ')\nprint()  # newline\n\n# Even numbers\nfor i in range(0, 20, 2):\n    print(i, end=' ')"},
                    ]},
                ]},
                {"title": "Week 3: Functions", "description": "Write reusable code.", "lessons": [
                    {"title": "Defining Functions", "description": "def, parameters, return.", "estimated_minutes": 30, "blocks": [
                        {"type": "markdown", "content": "## Functions\n\nA function is a named block of reusable code.\n\n```python\ndef function_name(parameters):\n    # code\n    return value\n```"},
                        {"type": "code", "content": "def add(a, b):\n    return a + b\n\ndef greet(name, greeting='Hello'):\n    return f'{greeting}, {name}!'\n\nprint(add(3, 4))\nprint(greet('Alice'))\nprint(greet('Bob', 'Hi'))"},
                        {"type": "markdown", "content": "### Exercise\nWrite a function `is_even(n)` that returns `True` if `n` is even."},
                        {"type": "code", "content": "def is_even(n):\n    # your code here\n    pass\n\nprint(is_even(4))  # True\nprint(is_even(7))  # False"},
                    ]},
                ]},
            ]
        },
        {
            "title": "Data Structures in Python",
            "description": "Lists, dictionaries, sets, and algorithms.",
            "subject": "Computer Science",
            "level": "intermediate",
            "default_language": "python",
            "sections": [
                {"title": "Week 1: Lists & Tuples", "description": "Ordered collections.", "lessons": [
                    {"title": "Lists", "description": "Creating and manipulating lists.", "estimated_minutes": 30, "blocks": [
                        {"type": "markdown", "content": "## Lists\n\nA list stores multiple values in order. Lists are **mutable** (you can change them)."},
                        {"type": "code", "content": "nums = [3, 1, 4, 1, 5, 9, 2, 6]\nprint(nums[0])       # first: 3\nprint(nums[-1])      # last: 6\nprint(nums[1:4])     # slice: [1, 4, 1]\nprint(len(nums))     # length: 8\n\nnums.append(5)       # add to end\nnums.sort()          # sort in place\nprint(nums)"},
                    ]},
                ]},
                {"title": "Week 2: Dictionaries", "description": "Key-value stores.", "lessons": [
                    {"title": "Dictionaries", "description": "The most useful data structure in Python.", "estimated_minutes": 35, "blocks": [
                        {"type": "markdown", "content": "## Dictionaries\n\nDictionaries map **keys** to **values**. Like a real dictionary: word → definition."},
                        {"type": "code", "content": "student = {\n    'name': 'Alice',\n    'age': 20,\n    'gpa': 3.9,\n    'courses': ['CS101', 'MATH201']\n}\n\nprint(student['name'])           # Alice\nprint(student.get('age', 0))    # 20\nstudent['year'] = 2             # add key\ndel student['age']              # remove key\nprint(student.keys())\nprint(student.values())"},
                    ]},
                ]},
            ]
        },
        {
            "title": "Introduction to R",
            "description": "Statistical computing and data analysis with R.",
            "subject": "Statistics",
            "level": "beginner",
            "default_language": "r",
            "sections": [
                {"title": "Week 1: R Basics", "description": "First steps in R.", "lessons": [
                    {"title": "Vectors and Operations", "description": "R's core data structure.", "estimated_minutes": 25, "blocks": [
                        {"type": "markdown", "content": "## R Vectors\n\nEverything in R is a vector. Even a single number is a vector of length 1."},
                        {"type": "code", "content": "# Create vectors\nx <- c(1, 2, 3, 4, 5)\ny <- c(10, 20, 30, 40, 50)\n\n# Arithmetic is element-wise\nprint(x + y)\nprint(x * 2)\nprint(mean(x))\nprint(sum(x))"},
                    ]},
                ]},
            ]
        },
    ]

    for t in templates:
        sections = t.pop("sections")
        db.add(CourseTemplate(id=uuid.uuid4(), structure={"sections": sections}, **t))
        print(f"  (created) Template: {t['title']}")


if __name__ == "__main__":
    asyncio.run(seed())
