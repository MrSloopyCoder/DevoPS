#!/bin/bash
# ══════════════════════════════════════════════════════════════
#  Infrastructure as Code — Server Provisioning Script
#  Provisions a fresh Ubuntu/Debian server from scratch.
#
#  Usage: bash scripts/provision.sh
#  Idempotent: safe to run multiple times.
# ══════════════════════════════════════════════════════════════

set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log()  { echo -e "${GREEN}[PROVISION]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }

log "Starting server provisioning..."

# ── 1. System update ──────────────────────────────────────────
log "Updating system packages..."
sudo apt-get update -qq
sudo apt-get upgrade -y -qq

# ── 2. Install Docker ─────────────────────────────────────────
if command -v docker &>/dev/null; then
    warn "Docker already installed: $(docker --version)"
else
    log "Installing Docker..."
    curl -fsSL https://get.docker.com | sudo sh
    sudo usermod -aG docker "$USER"
    log "Docker installed: $(docker --version)"
fi

# ── 3. Install Docker Compose ────────────────────────────────
if command -v docker compose &>/dev/null; then
    warn "Docker Compose already installed"
else
    log "Installing Docker Compose plugin..."
    sudo apt-get install -y docker-compose-plugin
    log "Docker Compose installed"
fi

# ── 4. Install Git ────────────────────────────────────────────
if command -v git &>/dev/null; then
    warn "Git already installed: $(git --version)"
else
    log "Installing Git..."
    sudo apt-get install -y git
fi

# ── 5. Install Make ───────────────────────────────────────────
sudo apt-get install -y make curl

# ── 6. Configure firewall ─────────────────────────────────────
log "Configuring UFW firewall..."
sudo ufw --force enable
sudo ufw allow ssh
sudo ufw allow 5000/tcp  # app
sudo ufw allow 80/tcp    # prod
sudo ufw status

# ── 7. Create app directory ───────────────────────────────────
log "Creating app directory..."
sudo mkdir -p /opt/expense-tracker
sudo chown "$USER":"$USER" /opt/expense-tracker

# ── 8. Clone or pull latest code ─────────────────────────────
REPO_URL="${REPO_URL:-https://github.com/YOUR_USERNAME/expense-tracker.git}"
if [ -d "/opt/expense-tracker/.git" ]; then
    log "Pulling latest code..."
    git -C /opt/expense-tracker pull
else
    log "Cloning repository..."
    git clone "$REPO_URL" /opt/expense-tracker
fi

# ── 9. Set up environment file ────────────────────────────────
if [ ! -f "/opt/expense-tracker/.env" ]; then
    log "Creating .env from template..."
    cp /opt/expense-tracker/.env.example /opt/expense-tracker/.env
    warn "Edit /opt/expense-tracker/.env with real secrets before starting!"
fi

log "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
log "Provisioning complete!"
log ""
log "Next steps:"
log "  1. Edit /opt/expense-tracker/.env"
log "  2. cd /opt/expense-tracker"
log "  3. make prod-up"
log "  4. make health"
log "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
