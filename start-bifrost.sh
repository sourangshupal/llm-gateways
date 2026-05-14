#!/usr/bin/env bash
# start-bifrost.sh — one-shot setup for Bifrost + Qdrant + Jaeger
# Run from project root: ./start-bifrost.sh
# Stop everything:       ./start-bifrost.sh stop

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"
CONFIG_FILE="$SCRIPT_DIR/config.json"
NETWORK="bifrost-net"

# ─── colours ──────────────────────────────────────────────────────────────────
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
ok()   { echo -e "${GREEN}✓ $*${NC}"; }
warn() { echo -e "${YELLOW}⚠ $*${NC}"; }
fail() { echo -e "${RED}✗ $*${NC}"; exit 1; }

# ─── stop mode ────────────────────────────────────────────────────────────────
if [[ "$1" == "stop" ]]; then
    echo "Stopping all services..."
    docker stop $(docker ps -q --filter ancestor=maximhq/bifrost) 2>/dev/null && ok "Bifrost stopped" || warn "Bifrost not running"
    docker stop $(docker ps -q --filter ancestor=qdrant/qdrant)   2>/dev/null && ok "Qdrant stopped"  || warn "Qdrant not running"
    docker stop jaeger 2>/dev/null && ok "Jaeger stopped" || warn "Jaeger not running"
    exit 0
fi

# ─── preflight checks ─────────────────────────────────────────────────────────
command -v docker &>/dev/null || fail "Docker not installed"

[[ -f "$ENV_FILE" ]]    || fail ".env file not found at $ENV_FILE"
[[ -f "$CONFIG_FILE" ]] || fail "config.json not found at $CONFIG_FILE"

source "$ENV_FILE"
[[ -n "$OPENAI_API_KEY" ]]    || fail "OPENAI_API_KEY not set in .env"
[[ -n "$ANTHROPIC_API_KEY" ]] || fail "ANTHROPIC_API_KEY not set in .env"
ok "Preflight checks passed"

# ─── stop any existing Bifrost containers ─────────────────────────────────────
RUNNING_BIFROST=$(docker ps -q --filter ancestor=maximhq/bifrost)
if [[ -n "$RUNNING_BIFROST" ]]; then
    docker stop $RUNNING_BIFROST > /dev/null
    ok "Stopped existing Bifrost container(s)"
fi

# ─── Docker network ───────────────────────────────────────────────────────────
if ! docker network inspect $NETWORK &>/dev/null; then
    docker network create $NETWORK > /dev/null
    ok "Created Docker network: $NETWORK"
else
    ok "Docker network exists: $NETWORK"
fi

# ─── Qdrant ───────────────────────────────────────────────────────────────────
if docker ps --filter ancestor=qdrant/qdrant --format "{{.ID}}" | grep -q .; then
    QDRANT_ID=$(docker ps --filter ancestor=qdrant/qdrant --format "{{.ID}}")
    ok "Qdrant already running ($QDRANT_ID)"
else
    QDRANT_ID=$(docker run -d \
        --name qdrant-bifrost \
        -p 6333:6333 \
        -p 6334:6334 \
        qdrant/qdrant)
    ok "Qdrant started ($QDRANT_ID)"
fi

# Connect Qdrant to network with alias (idempotent)
docker network connect --alias qdrant $NETWORK $QDRANT_ID 2>/dev/null || true
ok "Qdrant on $NETWORK (alias: qdrant)"

# ─── Jaeger ───────────────────────────────────────────────────────────────────
if docker ps --filter name=jaeger --format "{{.ID}}" | grep -q .; then
    JAEGER_ID=$(docker ps --filter name=jaeger --format "{{.ID}}")
    ok "Jaeger already running ($JAEGER_ID)"
else
    JAEGER_ID=$(docker run -d \
        --name jaeger \
        --restart unless-stopped \
        -p 4317:4317 \
        -p 16686:16686 \
        jaegertracing/all-in-one:latest)
    ok "Jaeger started ($JAEGER_ID)"
fi

docker network connect --alias jaeger $NETWORK $JAEGER_ID 2>/dev/null || true
ok "Jaeger on $NETWORK (alias: jaeger)"

# ─── Bifrost ──────────────────────────────────────────────────────────────────
BIFROST_ID=$(docker run -d \
    --network $NETWORK \
    -p 8080:8080 \
    -e OPENAI_API_KEY="$OPENAI_API_KEY" \
    -e ANTHROPIC_API_KEY="$ANTHROPIC_API_KEY" \
    -v "$CONFIG_FILE":/app/data/config.json \
    maximhq/bifrost)
ok "Bifrost starting ($BIFROST_ID)..."

# ─── wait for healthy ─────────────────────────────────────────────────────────
echo "Waiting for Bifrost to be healthy..."
for i in $(seq 1 24); do
    STATUS=$(docker inspect --format='{{.State.Health.Status}}' $BIFROST_ID 2>/dev/null)
    HEALTH=$(curl -s http://localhost:8080/health 2>/dev/null | grep -o '"status":"ok"' || true)
    if [[ "$STATUS" == "healthy" || -n "$HEALTH" ]]; then
        ok "Bifrost is healthy"
        break
    fi
    if [[ $i -eq 24 ]]; then
        fail "Bifrost did not become healthy in 120s — check: docker logs $BIFROST_ID"
    fi
    sleep 5
done

# ─── verify plugins ───────────────────────────────────────────────────────────
OTEL_OK=$(docker logs $BIFROST_ID 2>&1 | grep "plugin status: otel - active" || true)
CACHE_OK=$(docker logs $BIFROST_ID 2>&1 | grep "plugin status: semantic_cache - active" || true)
[[ -n "$OTEL_OK" ]]  && ok "Plugin: otel active"          || warn "Plugin: otel not active — check config.json"
[[ -n "$CACHE_OK" ]] && ok "Plugin: semantic_cache active" || warn "Plugin: semantic_cache not active — check config.json"

# ─── summary ─────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════"
echo "  All services running"
echo "═══════════════════════════════════════════"
echo "  Bifrost UI  → http://localhost:8080"
echo "  Jaeger UI   → http://localhost:16686"
echo "  Qdrant REST → http://localhost:6333"
echo "  Qdrant gRPC → localhost:6334"
echo "═══════════════════════════════════════════"
echo ""
echo "  Stop all:  ./start-bifrost.sh stop"
echo ""
