"""
Course content API: sections, lessons, content blocks, templates, AI outline generation.
"""
import uuid
from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.content import CourseSection, Lesson, ContentBlock, LessonProgress, CourseTemplate
from app.models.course import Course
from app.models.user import User, UserRole
from app.services.auth_service import get_current_verified_user
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError, NotFoundError
from app.config import get_settings

router = APIRouter(tags=["content"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]
settings = get_settings()


# ── Templates ─────────────────────────────────────────────────────────────────

@router.get("/templates")
async def list_templates(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CourseTemplate).order_by(CourseTemplate.title))
    return [_template_out(t) for t in result.scalars().all()]


def _template_out(t: CourseTemplate) -> dict:
    return {
        "id": str(t.id),
        "title": t.title,
        "description": t.description,
        "subject": t.subject,
        "level": t.level,
        "default_language": t.default_language,
        "section_count": len(t.structure.get("sections", [])),
    }


# ── AI Outline Generation ─────────────────────────────────────────────────────

class GenerateOutlineRequest(BaseModel):
    topic: str
    level: str = "beginner"
    weeks: int = 6
    language: str = "python"
    template_id: Optional[str] = None


@router.post("/courses/{course_id}/generate-outline")
async def generate_outline(
    course_id: uuid.UUID,
    body: GenerateOutlineRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await _require_professor(course_id, current_user, db)

    if body.template_id:
        tpl_result = await db.execute(select(CourseTemplate).where(CourseTemplate.id == uuid.UUID(body.template_id)))
        tpl = tpl_result.scalar_one_or_none()
        if tpl:
            return {"source": "template", "outline": tpl.structure}

    if settings.openai_api_key and settings.feature_ai_grading_enabled:
        outline = await _ai_generate_outline(body)
        return {"source": "ai", "outline": outline}

    return {"source": "default", "outline": _default_outline(body.topic, body.weeks, body.language)}


async def _ai_generate_outline(body: GenerateOutlineRequest) -> dict:
    import openai
    client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    prompt = f"""Create a {body.weeks}-week course outline for "{body.topic}" (level: {body.level}, language: {body.language}).
Return JSON with this structure:
{{
  "sections": [
    {{
      "title": "Week 1: ...",
      "description": "...",
      "lessons": [
        {{
          "title": "Lesson title",
          "description": "What students will learn",
          "estimated_minutes": 20,
          "blocks": [
            {{"type": "markdown", "content": "## Introduction\\n..."}},
            {{"type": "code", "content": "# starter code here\\nprint('hello')"}}
          ]
        }}
      ]
    }}
  ]
}}
Return only valid JSON, no markdown fences."""
    resp = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_tokens=2000,
    )
    import json
    return json.loads(resp.choices[0].message.content)


def _default_outline(topic: str, weeks: int, language: str) -> dict:
    """Structured fallback when no AI key — generic programming course skeleton."""
    base = [
        {
            "title": f"Week 1: Introduction to {topic}",
            "description": f"Get started with {topic}. Set up your environment and write your first program.",
            "lessons": [
                {
                    "title": "Getting Started",
                    "description": "Overview, goals, and first steps.",
                    "estimated_minutes": 20,
                    "blocks": [
                        {"type": "markdown", "content": f"## Welcome to {topic}\n\nIn this course you will learn the fundamentals of **{topic}**.\n\n### What you'll build\n- Real programs that solve real problems\n- Confidence to write and debug code\n\n### Prerequisites\n- No prior experience needed"},
                        {"type": "code", "content": f"# Your first {language} program\nprint('Hello, {topic}!')"},
                        {"type": "markdown", "content": "### Try it yourself\nEdit the code above and press **Run** to see the output."},
                    ]
                },
                {
                    "title": "Core Concepts",
                    "description": "Variables, data types, and basic operations.",
                    "estimated_minutes": 30,
                    "blocks": [
                        {"type": "markdown", "content": "## Variables and Data Types\n\nVariables store values. Every value has a **type**."},
                        {"type": "code", "content": "# Variables\nname = 'Alice'\nage = 20\nheight = 1.75\nprint(name, age, height)"},
                        {"type": "markdown", "content": "## Arithmetic\n\nPython can do math:"},
                        {"type": "code", "content": "a = 10\nb = 3\nprint(a + b)   # addition\nprint(a - b)   # subtraction\nprint(a * b)   # multiplication\nprint(a / b)   # division\nprint(a % b)   # remainder\nprint(a ** b)  # power"},
                    ]
                }
            ]
        },
        {
            "title": f"Week 2: Control Flow",
            "description": "Make decisions and repeat actions with conditionals and loops.",
            "lessons": [
                {
                    "title": "Conditionals",
                    "description": "if, elif, else — making decisions in code.",
                    "estimated_minutes": 25,
                    "blocks": [
                        {"type": "markdown", "content": "## Making Decisions\n\nUse `if` to run code only when a condition is true."},
                        {"type": "code", "content": "score = 75\n\nif score >= 90:\n    print('A')\nelif score >= 75:\n    print('B')\nelif score >= 60:\n    print('C')\nelse:\n    print('F')"},
                        {"type": "markdown", "content": "### Exercise\nChange `score` to different values and observe the output."},
                    ]
                },
                {
                    "title": "Loops",
                    "description": "for and while loops — repeating actions.",
                    "estimated_minutes": 30,
                    "blocks": [
                        {"type": "markdown", "content": "## For Loops\n\nRepeat for each item in a sequence."},
                        {"type": "code", "content": "for i in range(5):\n    print(f'Iteration {i}')"},
                        {"type": "markdown", "content": "## While Loops\n\nRepeat while a condition is true."},
                        {"type": "code", "content": "count = 0\nwhile count < 5:\n    print(f'count = {count}')\n    count += 1"},
                    ]
                }
            ]
        },
        {
            "title": f"Week 3: Functions",
            "description": "Write reusable blocks of code.",
            "lessons": [
                {
                    "title": "Defining and Calling Functions",
                    "description": "def, return, parameters.",
                    "estimated_minutes": 30,
                    "blocks": [
                        {"type": "markdown", "content": "## Functions\n\nA function is a reusable piece of code."},
                        {"type": "code", "content": "def greet(name):\n    return f'Hello, {name}!'\n\nprint(greet('Alice'))\nprint(greet('Bob'))"},
                        {"type": "markdown", "content": "### Exercise\nWrite a function `add(a, b)` that returns the sum of two numbers."},
                        {"type": "code", "content": "def add(a, b):\n    # your code here\n    pass\n\nprint(add(3, 4))  # should print 7"},
                    ]
                }
            ]
        },
    ]
    # Pad to requested weeks with placeholder sections
    for w in range(len(base) + 1, weeks + 1):
        base.append({
            "title": f"Week {w}: Advanced Topics",
            "description": f"Week {w} content — customize this section for your course.",
            "lessons": [
                {
                    "title": "Coming Soon",
                    "description": "Add your content here.",
                    "estimated_minutes": 20,
                    "blocks": [
                        {"type": "markdown", "content": f"## Week {w}\n\nAdd your lesson content here. You can:\n- Write explanations in **markdown**\n- Add runnable **code** cells\n- Mix text and code freely"},
                        {"type": "code", "content": "# Add your example code here\nprint('Hello!')"},
                    ]
                }
            ]
        })
    return {"sections": base[:weeks]}


# ── File upload → lesson blocks ───────────────────────────────────────────────

@router.post("/courses/{course_id}/upload-content")
async def upload_content(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    file: UploadFile = File(...),
):
    """Parse .py / .md / .rmd / .ipynb file into an outline preview (no DB write)."""
    await _require_professor(course_id, current_user, db)
    raw = await file.read()
    text = raw.decode("utf-8", errors="replace")
    fname = (file.filename or "").lower()

    if fname.endswith(".py"):
        outline = _parse_python(text)
    elif fname.endswith(".rmd"):
        outline = _parse_rmd(text)
    elif fname.endswith(".ipynb"):
        outline = _parse_ipynb(raw)
    else:
        outline = _parse_markdown(text)

    return {"sections": outline, "filename": file.filename}


def _parse_python(text: str) -> list:
    """Convert .py file → notebook sections.
    Strategy: consecutive # comments become markdown blocks, code sections stay as code.
    Top-level docstrings (triple-quoted at file start) become an intro markdown block.
    """
    import re
    lines = text.split("\n")
    blocks: list[dict] = []
    current_type: str | None = None
    buffer: list[str] = []

    def flush():
        if not buffer:
            return
        content = "\n".join(buffer).strip()
        if not content:
            return
        blocks.append({"type": current_type, "content": content})
        buffer.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("#"):
            comment = stripped[1:].lstrip()
            if current_type == "code":
                flush()
                current_type = "markdown"
            elif current_type != "markdown":
                current_type = "markdown"
            buffer.append(comment)
        elif stripped == "" and current_type == "markdown":
            flush()
            current_type = None
        else:
            if current_type == "markdown":
                flush()
                current_type = "code"
            elif current_type != "code":
                current_type = "code"
            buffer.append(line)
        i += 1

    flush()

    if not blocks:
        blocks = [{"type": "code", "content": text.strip()}]

    lesson_blocks = [{"type": b["type"], "content": b["content"], "language": "python"} for b in blocks]
    return [{"title": "Lesson 1", "description": "Converted from .py file", "estimated_minutes": 20, "lessons": [
        {"title": "Main Content", "description": "Imported from your Python file", "estimated_minutes": 20, "blocks": lesson_blocks}
    ]}]


def _parse_markdown(text: str) -> list:
    """Convert .md file → sections/lessons split by ## headers."""
    import re
    parts = re.split(r"^(#{1,2} .+)$", text, flags=re.MULTILINE)
    sections = []
    current_title = "Introduction"
    current_content: list[str] = []

    def make_blocks(content: str) -> list[dict]:
        pieces = re.split(r"```(\w*)\n([\s\S]*?)```", content)
        blocks = []
        for j, piece in enumerate(pieces):
            if j % 3 == 0:
                t = piece.strip()
                if t:
                    blocks.append({"type": "markdown", "content": t, "language": "python"})
            elif j % 3 == 1:
                lang = piece or "python"
                pass
            else:
                lang_idx = j - 1
                lang = pieces[lang_idx] if lang_idx < len(pieces) else "python"
                if piece.strip():
                    blocks.append({"type": "code", "content": piece.strip(), "language": lang or "python"})
        return blocks

    for part in parts:
        if re.match(r"^#{1,2} .+$", part):
            if current_content:
                content_str = "\n".join(current_content).strip()
                bks = make_blocks(content_str)
                sections.append({
                    "title": current_title,
                    "description": "",
                    "estimated_minutes": max(5, len(bks) * 5),
                    "blocks": bks,
                })
            current_title = re.sub(r"^#{1,2} ", "", part)
            current_content = []
        else:
            current_content.append(part)

    if current_content:
        content_str = "\n".join(current_content).strip()
        bks = make_blocks(content_str)
        if bks:
            sections.append({
                "title": current_title,
                "description": "",
                "estimated_minutes": max(5, len(bks) * 5),
                "blocks": bks,
            })

    if not sections:
        sections = [{"title": "Content", "description": "", "estimated_minutes": 20,
                     "blocks": [{"type": "markdown", "content": text.strip(), "language": "python"}]}]

    return [{"title": "Week 1: Imported Content", "description": "Converted from .md file", "estimated_minutes": 30, "lessons": sections}]


def _parse_rmd(text: str) -> list:
    """Convert .Rmd file → sections (same as markdown but R code chunks)."""
    import re
    converted = re.sub(r"```\{r[^}]*\}", "```r", text)
    result = _parse_markdown(converted)
    for sec in result:
        for lesson in sec.get("lessons", []):
            for block in lesson.get("blocks", []):
                if block.get("language") == "r" or block.get("type") == "code":
                    block["language"] = "r"
    if result:
        result[0]["title"] = "Week 1: Imported Content"
        result[0]["description"] = "Converted from .Rmd file"
    return result


def _parse_ipynb(raw: bytes) -> list:
    """Convert Jupyter notebook JSON → sections."""
    import json
    try:
        nb = json.loads(raw)
    except Exception:
        return [{"title": "Week 1", "description": "", "estimated_minutes": 20, "lessons": [
            {"title": "Notebook Content", "description": "", "estimated_minutes": 20, "blocks": [
                {"type": "markdown", "content": "Could not parse notebook.", "language": "python"}
            ]}
        ]}]

    blocks = []
    lang = "python"
    try:
        lang = nb.get("metadata", {}).get("kernelspec", {}).get("language", "python")
    except Exception:
        pass

    for cell in nb.get("cells", []):
        source = "".join(cell.get("source", []))
        if not source.strip():
            continue
        cell_type = cell.get("cell_type", "code")
        if cell_type == "markdown":
            blocks.append({"type": "markdown", "content": source, "language": lang})
        elif cell_type == "code":
            blocks.append({"type": "code", "content": source, "language": lang})
        elif cell_type == "raw":
            blocks.append({"type": "markdown", "content": source, "language": lang})

    return [{"title": "Week 1: Notebook Import", "description": "Converted from .ipynb", "estimated_minutes": 30, "lessons": [
        {"title": "Imported Notebook", "description": "All cells from your Jupyter notebook", "estimated_minutes": 30, "blocks": blocks}
    ]}]


# ── Apply outline / template to course ───────────────────────────────────────

class ApplyOutlineRequest(BaseModel):
    outline: dict


@router.post("/courses/{course_id}/apply-outline", status_code=201)
async def apply_outline(
    course_id: uuid.UUID,
    body: ApplyOutlineRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await _require_professor(course_id, current_user, db)

    # Remove existing content first
    existing = await db.execute(select(CourseSection).where(CourseSection.course_id == course_id))
    for s in existing.scalars().all():
        await db.delete(s)
    await db.flush()

    sections_data = body.outline.get("sections", [])
    for si, sec_data in enumerate(sections_data):
        section = CourseSection(
            id=uuid.uuid4(),
            course_id=course_id,
            title=sec_data.get("title", f"Section {si + 1}"),
            description=sec_data.get("description"),
            order_index=si,
        )
        db.add(section)
        await db.flush()

        for li, lesson_data in enumerate(sec_data.get("lessons", [])):
            lesson = Lesson(
                id=uuid.uuid4(),
                section_id=section.id,
                title=lesson_data.get("title", f"Lesson {li + 1}"),
                description=lesson_data.get("description"),
                order_index=li,
                estimated_minutes=lesson_data.get("estimated_minutes", 20),
            )
            db.add(lesson)
            await db.flush()

            for bi, block_data in enumerate(lesson_data.get("blocks", [])):
                db.add(ContentBlock(
                    id=uuid.uuid4(),
                    lesson_id=lesson.id,
                    block_type=block_data.get("type", "markdown"),
                    content=block_data.get("content", ""),
                    language=block_data.get("language", "python"),
                    order_index=bi,
                ))

    return {"created_sections": len(sections_data)}


# ── Sections CRUD ─────────────────────────────────────────────────────────────

class SectionCreate(BaseModel):
    title: str
    description: Optional[str] = None


@router.get("/courses/{course_id}/sections")
async def list_sections(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await assert_course_access(course_id, current_user, db)
    result = await db.execute(
        select(CourseSection)
        .options(selectinload(CourseSection.lessons).selectinload(Lesson.blocks))
        .where(CourseSection.course_id == course_id)
        .order_by(CourseSection.order_index)
    )
    return [_section_out(s) for s in result.scalars().all()]


@router.post("/courses/{course_id}/sections", status_code=201)
async def create_section(
    course_id: uuid.UUID,
    body: SectionCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await _require_professor(course_id, current_user, db)
    count_result = await db.execute(select(CourseSection).where(CourseSection.course_id == course_id))
    count = len(count_result.scalars().all())
    section = CourseSection(id=uuid.uuid4(), course_id=course_id, title=body.title, description=body.description, order_index=count)
    db.add(section)
    await db.flush()
    return _section_out(section)


@router.patch("/sections/{section_id}")
async def update_section(
    section_id: uuid.UUID,
    body: SectionCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    section = await _require_section(section_id, db)
    await _require_professor(section.course_id, current_user, db)
    section.title = body.title
    if body.description is not None:
        section.description = body.description
    return _section_out(section)


@router.delete("/sections/{section_id}", status_code=204)
async def delete_section(
    section_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    section = await _require_section(section_id, db)
    await _require_professor(section.course_id, current_user, db)
    await db.delete(section)


# ── Lessons CRUD ──────────────────────────────────────────────────────────────

class LessonCreate(BaseModel):
    title: str
    description: Optional[str] = None
    estimated_minutes: int = 20


@router.post("/sections/{section_id}/lessons", status_code=201)
async def create_lesson(
    section_id: uuid.UUID,
    body: LessonCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    section = await _require_section(section_id, db)
    await _require_professor(section.course_id, current_user, db)
    count_result = await db.execute(select(Lesson).where(Lesson.section_id == section_id))
    count = len(count_result.scalars().all())
    lesson = Lesson(id=uuid.uuid4(), section_id=section_id, title=body.title, description=body.description, estimated_minutes=body.estimated_minutes, order_index=count)
    db.add(lesson)
    await db.flush()
    return _lesson_out(lesson)


@router.get("/lessons/{lesson_id}")
async def get_lesson(
    lesson_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await assert_course_access(section.course_id, current_user, db)

    progress = None
    if current_user.role == UserRole.STUDENT:
        p_result = await db.execute(
            select(LessonProgress).where(LessonProgress.lesson_id == lesson_id, LessonProgress.student_id == current_user.id)
        )
        progress = p_result.scalar_one_or_none()
        if not progress:
            progress = LessonProgress(id=uuid.uuid4(), lesson_id=lesson_id, student_id=current_user.id)
            db.add(progress)

    out = _lesson_out(lesson)
    out["progress"] = {"started": True, "completed": progress.completed_at is not None} if progress else None
    return out


@router.patch("/lessons/{lesson_id}")
async def update_lesson(
    lesson_id: uuid.UUID,
    body: LessonCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)
    lesson.title = body.title
    if body.description is not None:
        lesson.description = body.description
    lesson.estimated_minutes = body.estimated_minutes
    return _lesson_out(lesson)


@router.delete("/lessons/{lesson_id}", status_code=204)
async def delete_lesson(
    lesson_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)
    await db.delete(lesson)


@router.post("/lessons/{lesson_id}/complete", status_code=200)
async def mark_lesson_complete(
    lesson_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    p_result = await db.execute(
        select(LessonProgress).where(LessonProgress.lesson_id == lesson_id, LessonProgress.student_id == current_user.id)
    )
    progress = p_result.scalar_one_or_none()
    if not progress:
        progress = LessonProgress(id=uuid.uuid4(), lesson_id=lesson_id, student_id=current_user.id)
        db.add(progress)
    progress.completed_at = datetime.now(timezone.utc)
    return {"completed": True}


# ── Content Blocks CRUD ───────────────────────────────────────────────────────

class BlockCreate(BaseModel):
    block_type: str = "markdown"  # markdown | code | heading
    content: str = ""
    language: str = "python"


class BlockBatch(BaseModel):
    blocks: list[dict]


@router.get("/lessons/{lesson_id}/blocks")
async def list_blocks(
    lesson_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await assert_course_access(section.course_id, current_user, db)
    return [_block_out(b) for b in lesson.blocks]


@router.post("/lessons/{lesson_id}/blocks", status_code=201)
async def add_block(
    lesson_id: uuid.UUID,
    body: BlockCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)
    block = ContentBlock(
        id=uuid.uuid4(), lesson_id=lesson_id,
        block_type=body.block_type, content=body.content,
        language=body.language, order_index=len(lesson.blocks),
    )
    db.add(block)
    await db.flush()
    return _block_out(block)


@router.put("/lessons/{lesson_id}/blocks")
async def save_all_blocks(
    lesson_id: uuid.UUID,
    body: BlockBatch,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Replace all blocks for a lesson (full save from editor)."""
    lesson = await _require_lesson_full(lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)

    for b in lesson.blocks:
        await db.delete(b)
    await db.flush()

    for i, bd in enumerate(body.blocks):
        db.add(ContentBlock(
            id=uuid.uuid4(), lesson_id=lesson_id,
            block_type=bd.get("block_type", "markdown"),
            content=bd.get("content", ""),
            language=bd.get("language", "python"),
            order_index=i,
        ))
    return {"saved": len(body.blocks)}


@router.patch("/blocks/{block_id}")
async def update_block(
    block_id: uuid.UUID,
    body: BlockCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(ContentBlock).where(ContentBlock.id == block_id))
    block = result.scalar_one_or_none()
    if not block:
        raise NotFoundError("Block not found")
    lesson = await _require_lesson_full(block.lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)
    block.block_type = body.block_type
    block.content = body.content
    block.language = body.language
    return _block_out(block)


@router.delete("/blocks/{block_id}", status_code=204)
async def delete_block(
    block_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(ContentBlock).where(ContentBlock.id == block_id))
    block = result.scalar_one_or_none()
    if not block:
        raise NotFoundError("Block not found")
    lesson = await _require_lesson_full(block.lesson_id, db)
    section_result = await db.execute(select(CourseSection).where(CourseSection.id == lesson.section_id))
    section = section_result.scalar_one_or_none()
    await _require_professor(section.course_id, current_user, db)
    await db.delete(block)


# ── Run a code block (professor or student) ───────────────────────────────────

class RunBlockRequest(BaseModel):
    code: str
    language: str = "python"


@router.post("/blocks/{block_id}/run")
async def run_block(
    block_id: uuid.UUID,
    body: RunBlockRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    from app.services.code_runner import run_code
    result = await run_code(body.code, body.language)
    return {
        "output": result.get("stdout"),
        "error": result.get("stderr"),
        "execution_time_ms": result.get("duration_ms", 0),
    }


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _require_professor(course_id: uuid.UUID, user: User, db: AsyncSession):
    await assert_course_access(course_id, user, db)
    if user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can edit course content")


async def _require_section(section_id: uuid.UUID, db: AsyncSession) -> CourseSection:
    result = await db.execute(select(CourseSection).where(CourseSection.id == section_id))
    section = result.scalar_one_or_none()
    if not section:
        raise NotFoundError("Section not found")
    return section


async def _require_lesson_full(lesson_id: uuid.UUID, db: AsyncSession) -> Lesson:
    result = await db.execute(
        select(Lesson)
        .options(selectinload(Lesson.blocks))
        .where(Lesson.id == lesson_id)
    )
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise NotFoundError("Lesson not found")
    return lesson


def _section_out(s: CourseSection) -> dict:
    lessons = getattr(s, "lessons", []) or []
    return {
        "id": str(s.id),
        "course_id": str(s.course_id),
        "title": s.title,
        "description": s.description,
        "order_index": s.order_index,
        "lessons": [_lesson_summary(l) for l in lessons],
    }


def _lesson_summary(l: Lesson) -> dict:
    return {
        "id": str(l.id),
        "title": l.title,
        "description": l.description,
        "estimated_minutes": l.estimated_minutes,
        "order_index": l.order_index,
        "block_count": len(getattr(l, "blocks", []) or []),
    }


def _lesson_out(l: Lesson) -> dict:
    blocks = getattr(l, "blocks", []) or []
    return {
        "id": str(l.id),
        "section_id": str(l.section_id),
        "title": l.title,
        "description": l.description,
        "estimated_minutes": l.estimated_minutes,
        "order_index": l.order_index,
        "blocks": [_block_out(b) for b in blocks],
    }


def _block_out(b: ContentBlock) -> dict:
    return {
        "id": str(b.id),
        "lesson_id": str(b.lesson_id),
        "block_type": b.block_type,
        "content": b.content,
        "language": b.language,
        "order_index": b.order_index,
    }
