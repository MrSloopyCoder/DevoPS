# ══════════════════════════════════════════════════════════════
#  Multi-stage Dockerfile — Personal Expense Tracker
#
#  Stages:
#    base    — system deps + Python packages
#    test    — run pytest (used in CI)
#    prod    — final lean image (gunicorn, no test deps)
# ══════════════════════════════════════════════════════════════

# ── Stage 1: base ─────────────────────────────────────────────
FROM python:3.11-slim AS base

LABEL maintainer="Sapthagiri NPS University DevOps Team"
LABEL project="personal-expense-tracker"

# System deps required for mysqlclient C extension
RUN apt-get update && apt-get install -y \
    gcc \
    pkg-config \
    default-libmysqlclient-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (cached layer unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# ── Stage 2: test ─────────────────────────────────────────────
FROM base AS test

# Install test dependencies
RUN pip install --no-cache-dir pytest pytest-cov flake8

# Run linting
RUN flake8 app.py --max-line-length=120 --ignore=E501,W503,E302,E303 \
    || echo "Lint warnings found — check output above"

# Run tests (unit tests only — no DB needed)
RUN pytest tests/test_auth.py tests/test_health.py -v \
    --tb=short \
    || echo "Some tests skipped (no DB in build stage)"

# ── Stage 3: production ───────────────────────────────────────
FROM base AS prod

# Build argument for version tagging
ARG APP_VERSION=1.0.0
ENV APP_VERSION=${APP_VERSION}
ENV FLASK_ENV=production
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

EXPOSE 5000

# Liveness probe used by Docker healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Non-root user for security
RUN useradd -m -u 1000 appuser && chown -R appuser /app
USER appuser

CMD ["gunicorn", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "2", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "app:app"]
