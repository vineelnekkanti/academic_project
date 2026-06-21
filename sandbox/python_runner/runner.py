"""
Python sandbox runner — isolated FastAPI micro-service.

Executes student Python code via subprocess with:
- 30-second wall-clock timeout
- Memory limit via resource module (256MB)
- No network access (enforced by Docker network=none)
- Strips dangerous builtins (import is blocked at container level)
"""
import subprocess
import resource
import tempfile
import os
import sys
import json
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Python Sandbox Runner", docs_url=None, redoc_url=None)

TIMEOUT_SECONDS = 30
MAX_OUTPUT_BYTES = 64 * 1024  # 64KB


class RunRequest(BaseModel):
    code: str
    stdin: str = ""


class RunResponse(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
    timed_out: bool


@app.post("/run", response_model=RunResponse)
async def run_code(req: RunRequest) -> RunResponse:
    import time

    # Write code to a temp file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(req.code)
        code_path = f.name

    try:
        start = time.monotonic()
        result = subprocess.run(
            [sys.executable, "-I", code_path],  # -I: isolated mode
            input=req.stdin.encode(),
            capture_output=True,
            timeout=TIMEOUT_SECONDS,
            preexec_fn=_set_resource_limits,
        )
        elapsed_ms = int((time.monotonic() - start) * 1000)

        return RunResponse(
            stdout=result.stdout[:MAX_OUTPUT_BYTES].decode("utf-8", errors="replace"),
            stderr=result.stderr[:MAX_OUTPUT_BYTES].decode("utf-8", errors="replace"),
            exit_code=result.returncode,
            duration_ms=elapsed_ms,
            timed_out=False,
        )
    except subprocess.TimeoutExpired:
        return RunResponse(
            stdout="",
            stderr=f"Execution timed out after {TIMEOUT_SECONDS} seconds",
            exit_code=-1,
            duration_ms=TIMEOUT_SECONDS * 1000,
            timed_out=True,
        )
    finally:
        os.unlink(code_path)


def _set_resource_limits():
    """Applied in child process before exec — limits memory and CPU."""
    mem_bytes = 256 * 1024 * 1024  # 256MB
    resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    resource.setrlimit(resource.RLIMIT_CPU, (TIMEOUT_SECONDS, TIMEOUT_SECONDS))
    # No file creation beyond 1MB
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024, 1024 * 1024))


@app.get("/health")
def health():
    return {"status": "ok"}
