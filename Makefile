# ══════════════════════════════════════════════════════════════
#  Makefile — Personal Expense Tracker
#  Single command centre for all DevOps operations.
#
#  Usage: make <target>
#  Run  : make help
# ══════════════════════════════════════════════════════════════

APP_NAME    := expense-tracker
IMAGE_NAME  := expense-tracker
VERSION     := $(shell git rev-parse --short HEAD 2>/dev/null || echo "dev")
PYTHON      := python

.DEFAULT_GOAL := help

# ── Help ──────────────────────────────────────────────────────
.PHONY: help
help:
	@echo ""
	@echo "  Personal Expense Tracker — DevOps Commands"
	@echo "  ══════════════════════════════════════════"
	@echo ""
	@echo "  Development"
	@echo "  ───────────"
	@echo "  make dev-up        Start dev environment (hot-reload)"
	@echo "  make dev-down      Stop dev environment"
	@echo "  make dev-logs      Tail dev logs"
	@echo "  make run           Run Flask locally (no Docker)"
	@echo ""
	@echo "  Testing"
	@echo "  ───────"
	@echo "  make lint          Run flake8 linter"
	@echo "  make test          Run unit tests"
	@echo "  make test-cov      Run tests with coverage report"
	@echo "  make test-all      Lint + unit tests + coverage"
	@echo ""
	@echo "  Docker"
	@echo "  ──────"
	@echo "  make build         Build production Docker image"
	@echo "  make build-dev     Build development Docker image"
	@echo ""
	@echo "  Environments"
	@echo "  ────────────"
	@echo "  make staging-up    Start staging environment (port 5001)"
	@echo "  make staging-down  Stop staging environment"
	@echo "  make prod-up       Start production environment (port 80)"
	@echo "  make prod-down     Stop production environment"
	@echo ""
	@echo "  Monitoring"
	@echo "  ──────────"
	@echo "  make health        Check /health endpoint"
	@echo "  make ready         Check /ready endpoint"
	@echo "  make metrics       Show /metrics output"
	@echo "  make monitor       Live terminal monitor (Ctrl+C to stop)"
	@echo "  make stats         Show Docker container stats"
	@echo ""
	@echo "  Database"
	@echo "  ────────"
	@echo "  make db-init       Initialise database schema"
	@echo "  make db-shell      Open MySQL shell in running container"
	@echo ""
	@echo "  Utilities"
	@echo "  ─────────"
	@echo "  make clean         Remove containers, volumes, images"
	@echo "  make rollback      Roll back to previous Docker image"
	@echo "  make version       Show current version (git SHA)"
	@echo ""

# ── Run locally ───────────────────────────────────────────────
.PHONY: run
run:
	$(PYTHON) app.py

# ── Lint ──────────────────────────────────────────────────────
.PHONY: lint
lint:
	@echo "Running flake8..."
	flake8 app.py --max-line-length=120 --ignore=E501,W503,E302,E303
	@echo "✅ Lint passed"

# ── Tests ─────────────────────────────────────────────────────
.PHONY: test
test:
	@echo "Running unit tests..."
	pytest tests/test_auth.py tests/test_health.py -v --tb=short

.PHONY: test-cov
test-cov:
	@echo "Running tests with coverage..."
	pytest tests/test_auth.py tests/test_health.py \
		-v --tb=short \
		--cov=app \
		--cov-report=term-missing \
		--cov-report=html:htmlcov
	@echo "Coverage report → htmlcov/index.html"

.PHONY: test-all
test-all: lint test-cov
	@echo "✅ All checks passed"

# ── Docker Build ──────────────────────────────────────────────
.PHONY: build
build:
	@echo "Building production image (version: $(VERSION))..."
	docker build --target prod \
		--build-arg APP_VERSION=$(VERSION) \
		-t $(IMAGE_NAME):$(VERSION) \
		-t $(IMAGE_NAME):latest .
	@echo "✅ Image built: $(IMAGE_NAME):$(VERSION)"

.PHONY: build-dev
build-dev:
	@echo "Building dev image..."
	docker build --target base -t $(IMAGE_NAME):dev .

# ── Development Environment ───────────────────────────────────
.PHONY: dev-up
dev-up:
	@echo "Starting dev environment..."
	docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build

.PHONY: dev-down
dev-down:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml down

.PHONY: dev-logs
dev-logs:
	docker compose -f docker-compose.yml -f docker-compose.dev.yml logs -f web

# ── Staging Environment ───────────────────────────────────────
.PHONY: staging-up
staging-up:
	@echo "Starting staging environment (port 5001)..."
	APP_VERSION=$(VERSION) \
	docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d --build
	@echo "✅ Staging: http://localhost:5001"

.PHONY: staging-down
staging-down:
	docker compose -f docker-compose.yml -f docker-compose.staging.yml down

# ── Production Environment ────────────────────────────────────
.PHONY: prod-up
prod-up:
	@echo "Starting production environment (port 80)..."
	APP_VERSION=$(VERSION) \
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
	@echo "✅ Production: http://localhost"

.PHONY: prod-down
prod-down:
	docker compose -f docker-compose.yml -f docker-compose.prod.yml down

# ── Monitoring ────────────────────────────────────────────────
.PHONY: health
health:
	@curl -s http://localhost:5000/health | python -m json.tool

.PHONY: ready
ready:
	@curl -s http://localhost:5000/ready | python -m json.tool

.PHONY: metrics
metrics:
	@curl -s http://localhost:5000/metrics

.PHONY: monitor
monitor:
	$(PYTHON) monitoring/healthcheck.py

.PHONY: stats
stats:
	@docker stats expense_web expense_db --no-stream \
		--format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}"

# ── Database ──────────────────────────────────────────────────
.PHONY: db-init
db-init:
	@echo "Initialising database..."
	Get-Content schema.sql | mysql -u root -p

.PHONY: db-shell
db-shell:
	docker exec -it expense_db mysql -u tracker_user -ptracker_pass expense_tracker

# ── Utilities ─────────────────────────────────────────────────
.PHONY: clean
clean:
	@echo "Stopping and removing everything..."
	docker compose down -v --remove-orphans 2>/dev/null || true
	docker rmi $(IMAGE_NAME):latest $(IMAGE_NAME):dev 2>/dev/null || true
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	@echo "✅ Cleaned"

.PHONY: rollback
rollback:
	bash scripts/rollback.sh

.PHONY: version
version:
	@echo "Version: $(VERSION)"
