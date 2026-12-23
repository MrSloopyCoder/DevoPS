#!/bin/bash
# ── Container resource usage snapshot ─────────────────────────
# Shows CPU, memory, and network I/O for all expense-tracker containers.
# Usage: bash monitoring/docker-stats.sh

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Expense Tracker — Container Stats"
echo "  $(date '+%Y-%m-%d %H:%M:%S')"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

docker stats expense_web expense_db \
  --no-stream \
  --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"

echo ""
echo "  Health endpoints:"
echo "  Liveness  → curl http://localhost:5000/health"
echo "  Readiness → curl http://localhost:5000/ready"
echo "  Metrics   → curl http://localhost:5000/metrics"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
