# Bifrost Setup Guide

Complete setup for Bifrost + Qdrant + Jaeger for the LLM Gateway Comparison notebook.

---

## Quick Start

```bash
# Start everything in one shot
./start-bifrost.sh

# Stop everything
./start-bifrost.sh stop
```

---

## What Gets Started

| Service | Purpose | URL |
|---------|---------|-----|
| **Bifrost** | LLM gateway (OpenAI/Anthropic proxy) | `http://localhost:8080` |
| **Qdrant** | Vector DB for semantic cache | `http://localhost:6333` |
| **Jaeger** | OTEL trace collector + UI | `http://localhost:16686` |

All three run on a shared Docker network (`bifrost-net`) so they communicate by container hostname.

---

## Prerequisites

### 1. Docker Desktop
Must be running. Download: https://www.docker.com/products/docker-desktop

### 2. `.env` file in project root
```dotenv
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
PORTKEY_API_KEY=pk-...
```
Keys are read by the bash script and passed to Bifrost at startup. Never hardcoded.

### 3. `config.json` in project root
Already configured — do not edit unless adding providers. See [Configuration](#configuration) below.

---

## Architecture

```
Notebook (Python)
    │
    │  HTTP :8080
    ▼
┌─────────────────────────────────────┐
│  Bifrost  (maximhq/bifrost)          │
│  ├─ Providers: OpenAI, Anthropic     │  ──→  OpenAI API
│  ├─ Plugin: semantic_cache           │  ──→  OpenAI API
│  ├─ Plugin: otel                     │  ──→  Jaeger :4317 (gRPC)
│  └─ Vector Store: Qdrant :6334       │  ──→  Qdrant gRPC
└─────────────────────────────────────┘
         (all on bifrost-net Docker network)
```

---

## Configuration

### `config.json` — full reference

```json
{
  "$schema": "https://www.getbifrost.ai/schema",

  "providers": {
    "openai": {
      "keys": [{
        "name": "primary",
        "value": "env.OPENAI_API_KEY",   ← reads from env, never hardcode
        "models": ["*"],
        "weight": 1.0
      }]
    },
    "anthropic": {
      "keys": [{
        "name": "primary",
        "value": "env.ANTHROPIC_API_KEY",
        "models": ["*"],
        "weight": 1.0
      }]
    }
  },

  "vector_store": {
    "enabled": true,
    "type": "qdrant",
    "config": {
      "host": "qdrant",    ← Docker network alias, NOT localhost
      "port": 6334,        ← gRPC port (NOT 6333 REST)
      "use_tls": false
    }
  },

  "plugins": [
    {
      "name": "otel",
      "enabled": true,
      "config": {
        "service_name": "bifrost",
        "collector_url": "jaeger:4317",  ← Docker network alias
        "trace_type": "genai_extension",
        "protocol": "grpc"
      }
    },
    {
      "name": "semantic_cache",
      "enabled": true,
      "config": {
        "provider": "openai",
        "embedding_model": "text-embedding-3-small",
        "dimension": 1536,
        "threshold": 0.85,
        "ttl": "5m",
        "cache_by_model": true,
        "cache_by_provider": true
      }
    }
  ]
}
```

### Key lessons learned

| Problem | Root Cause | Fix |
|---------|-----------|-----|
| `provider: unknown` in responses | Bifrost metadata in response body, not headers | Read `response["extra_fields"]["provider"]` |
| Semantic cache not hitting | Wrong header `x-bifrost-cache: true` | Use `x-bf-cache-key`, `x-bf-cache-type`, `x-bf-cache-threshold` |
| Qdrant dimension mismatch | Collection created with `dimension:1`, then sent 1536-dim vectors | Delete collection via REST, restart Bifrost to recreate |
| Jaeger traces not appearing | `BIFROST_OTEL_ENDPOINT` env var doesn't exist in Bifrost | Use `otel` plugin in `config.json` with `collector_url` |
| `--config` flag causes infinite loop | Entrypoint `parse_args` loops on unknown flags | Mount config to `/app/data/config.json`, no `--config` flag |
| Qdrant gRPC connection refused | Used port 6333 (REST) instead of 6334 (gRPC) | Change port to 6334 in config.json |

---

## Adding Providers

To add a new provider (e.g. Groq), add to `providers` in `config.json`:

```json
"groq": {
  "keys": [{
    "name": "primary",
    "value": "env.GROQ_API_KEY",
    "models": ["*"],
    "weight": 1.0
  }]
}
```

Then add `GROQ_API_KEY=...` to `.env` and restart with `./start-bifrost.sh`.

---

## Fallback / Failover

Per-request fallback via header:
```python
extra_headers={
    "x-bifrost-fallback-models": "anthropic/claude-haiku-4-5,openai/gpt-5.4-mini"
}
```

**Bifrost falls back on:** `5xx` server errors, `429` rate limits, `401` auth failures.

**Bifrost does NOT fall back on:** `404 model_not_found`, missing provider config.

---

## Semantic Cache

### How it works
1. Request arrives with `x-bf-cache-key` header
2. Bifrost generates embedding via `text-embedding-3-small`
3. Searches Qdrant for vectors with cosine similarity ≥ 0.85
4. HIT → return cached response (~400ms). MISS → call OpenAI, store result

### Required headers
```python
extra_headers={
    "x-bf-cache-key":       "any-string-key",   # mandatory to activate
    "x-bf-cache-type":      "semantic",          # or "direct" for exact hash only
    "x-bf-cache-threshold": "0.85"               # override similarity threshold
}
```

### Cache debug in response
```python
extra_fields = json.loads(raw.text).get("extra_fields", {})
cache_debug  = extra_fields.get("cache_debug", {})
# cache_debug["cache_hit"]   → True/False
# cache_debug["hit_type"]    → "semantic" | "direct" | None
# cache_debug["similarity"]  → 0.97... (semantic hits only)
```

### Reset cache (if dimension errors appear)
```bash
curl -X DELETE http://localhost:6333/collections/BifrostSemanticCachePlugin
./start-bifrost.sh stop && ./start-bifrost.sh
```

---

## OpenTelemetry Tracing

Traces appear in Jaeger at `http://localhost:16686` → service: `bifrost`.

Inject a custom trace ID per request:
```python
extra_headers={"x-bifrost-trace-id": "my-trace-001"}
```

If Jaeger was restarted, old traces are lost — rerun the cell to send a new trace.

---

## Prometheus Metrics

Not available as a built-in. Requires a separate `.so` plugin binary:
```
https://github.com/maximhq/bifrost/releases
```
For local demos, use the Bifrost logs API instead:
```bash
curl http://localhost:8080/api/logs?limit=10
```

---

## Troubleshooting

| Symptom | Check | Fix |
|---------|-------|-----|
| Bifrost `unhealthy` | `docker logs <id>` | Usually config error — check config.json schema |
| `failed to get config for provider` | Provider not set up | Add provider keys via Web UI or config.json |
| Cache always MISS | Check Qdrant collection | `curl localhost:6333/collections/BifrostSemanticCachePlugin` — verify `size: 1536` |
| Jaeger empty | otel plugin active? | `docker logs <bifrost-id> \| grep otel` — must show `plugin status: otel - active` |
| Port conflict on 8080 | Another process | `lsof -i :8080` then kill or change Bifrost port |

---

## Notebook Sections → Features

| Section | Feature | Status |
|---------|---------|--------|
| 3.1 | Basic completion via Bifrost | ✅ Working |
| 3.2 | Automatic failover | ✅ Working (fires on 5xx/429/401) |
| 3.3 | Weighted load balancing | ✅ Working |
| 3.4 | Semantic caching | ✅ Working (requires Qdrant) |
| 3.5 | Streaming | ✅ Working |
| 3.6 | Virtual keys & budgets | ✅ Working (create in Web UI) |
| 3.7 | Observability | ✅ Working (logs API) |
| 3.8 | OpenTelemetry tracing | ✅ Working (requires Jaeger) |
| 3.9 | MCP Gateway | ⚙️ Requires MCP servers configured in Web UI |
| 3.10 | Guardrails | ⚙️ Requires AWS Bedrock / Azure Content Safety |
| 3.11 | Cluster mode | ⚙️ Requires multiple Bifrost nodes |
| 3.12 | Secret manager | ⚙️ Requires HashiCorp Vault / cloud secret manager |
