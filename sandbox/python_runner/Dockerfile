FROM python:3.11-slim

# Security: no-root user
RUN groupadd -r runner && useradd -r -g runner runner

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn[standard]

COPY runner.py .

RUN chown -R runner:runner /app
USER runner

# No network egress — enforced by Docker Compose network: none
EXPOSE 8001

CMD ["uvicorn", "runner:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "1"]
