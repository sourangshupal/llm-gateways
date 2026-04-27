# 🧪 Jupyter Notebook Implementation Plan
## LLM Gateway Comparison: Vanilla SDK vs Bifrost vs Portkey
### Full Feature Showcase | Production-Grade Reference Notebook

---

> **Purpose:** This document is the complete implementation plan for a Jupyter Notebook that performs a structured, feature-by-feature comparison of:
> - **Vanilla SDKs** (OpenAI + Anthropic — raw, no gateway)
> - **Bifrost** (Go-based, open-source AI gateway by Maxim AI)
> - **Portkey** (TypeScript-based, open-source AI gateway, 2 trillion tokens/day)
>
> **Target Audience:** AI Engineers, ML Platform Teams, Researchers, Educators
> **Intended Use:** Pass this file to Claude Code for full notebook generation with complete, runnable code.

---

## 📦 Notebook Structure Overview

```
Section 0  →  Environment Setup & Prerequisites
Section 1  →  Baseline: Vanilla OpenAI & Anthropic SDK (No Gateway)
Section 2  →  Bifrost Setup & Architecture
Section 3  →  Bifrost Feature Showcase (All Features)
Section 4  →  Portkey Setup & Architecture
Section 5  →  Portkey Feature Showcase (All Features)
Section 6  →  Direct Feature-by-Feature Comparison (Side-by-Side)
Section 7  →  Performance Benchmarks (Latency Overhead Measurement)
Section 8  →  Cost Analysis & Semantic Caching Savings
Section 9  →  Agentic Workflows & MCP Gateway Comparison
Section 10 →  Verdict & Decision Matrix
```

---

## 🔧 Section 0: Environment Setup & Prerequisites

### 0.1 Python Version & Library Pinning

```python
# requirements block (pinned March 2026 versions)
# openai==1.75.0
# anthropic==0.49.0
# portkey-ai==1.12.0
# httpx==0.27.2
# pandas==2.2.2
# matplotlib==3.9.0
# seaborn==0.13.2
# rich==13.7.1
# python-dotenv==1.0.1
# jupyter==1.0.0
# ipywidgets==8.1.3
# tqdm==4.66.4
# asyncio (stdlib)
# time (stdlib)
# statistics (stdlib)
```

```python
# Cell: Install dependencies
!pip install openai anthropic portkey-ai httpx pandas matplotlib seaborn rich python-dotenv tqdm ipywidgets --quiet
```

### 0.2 Environment Variables

```python
# Cell: Load env vars
from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PORTKEY_API_KEY   = os.getenv("PORTKEY_API_KEY")    # from app.portkey.ai
BIFROST_BASE_URL  = os.getenv("BIFROST_BASE_URL", "http://localhost:8080")  # local self-hosted

# Validate
assert OPENAI_API_KEY,    "Missing OPENAI_API_KEY"
assert ANTHROPIC_API_KEY, "Missing ANTHROPIC_API_KEY"
assert PORTKEY_API_KEY,   "Missing PORTKEY_API_KEY"

print("✅ All environment variables loaded successfully")
```

### 0.3 Gateway Health Checks

```python
# Cell: Verify Bifrost is running
import httpx

def check_bifrost_health():
    try:
        r = httpx.get(f"{BIFROST_BASE_URL}/health", timeout=3)
        return r.status_code == 200
    except Exception as e:
        return False

# Cell: Verify Portkey gateway (cloud)
def check_portkey_health():
    try:
        r = httpx.get("https://api.portkey.ai/v1/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

print(f"Bifrost: {'✅ Online' if check_bifrost_health() else '❌ Offline — run: npx -y @maximhq/bifrost'}")
print(f"Portkey:  {'✅ Online' if check_portkey_health() else '❌ Offline'}")
```

### 0.4 Shared Test Prompts & Models

```python
# Cell: Define shared prompts and models used throughout the notebook
TEST_PROMPTS = {
    "simple":     "What is the capital of France?",
    "reasoning":  "Explain the difference between RAG and fine-tuning in 3 bullet points.",
    "code":       "Write a Python function that validates an email address using regex.",
    "long_form":  "Write a detailed explanation of transformer attention mechanisms.",
    "duplicate1": "What is LangChain used for?",          # for caching demos
    "duplicate2": "What is LangChain primarily used for?" # semantically similar to duplicate1
}

OPENAI_MODEL     = "gpt-4o-mini"
ANTHROPIC_MODEL  = "claude-3-5-haiku-20241022"
FALLBACK_MODEL   = "gpt-3.5-turbo"  # for fallover demos
```

---

## 🔵 Section 1: Baseline — Vanilla OpenAI & Anthropic SDK

> **Goal:** Establish the raw baseline. Show what developers do WITHOUT any gateway — highlighting all the problems this creates at scale.

### 1.1 Vanilla OpenAI SDK — Basic Chat Completion

```python
# Cell: Raw OpenAI SDK call
from openai import OpenAI
import time

client_openai = OpenAI(api_key=OPENAI_API_KEY)

def vanilla_openai_call(prompt: str) -> dict:
    start = time.perf_counter()
    response = client_openai.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "content":    response.choices[0].message.content,
        "latency_ms": round(latency_ms, 2),
        "tokens":     response.usage.total_tokens,
        "cost_usd":   None  # no built-in cost tracking
    }

result = vanilla_openai_call(TEST_PROMPTS["simple"])
print(result)
```

### 1.2 Vanilla Anthropic SDK — Basic Chat Completion

```python
# Cell: Raw Anthropic SDK call
import anthropic

client_anthropic = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def vanilla_anthropic_call(prompt: str) -> dict:
    start = time.perf_counter()
    message = client_anthropic.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}]
    )
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "content":    message.content[0].text,
        "latency_ms": round(latency_ms, 2),
        "tokens":     message.usage.input_tokens + message.usage.output_tokens,
        "cost_usd":   None
    }

result = vanilla_anthropic_call(TEST_PROMPTS["reasoning"])
print(result)
```

### 1.3 Vanilla Streaming — OpenAI

```python
# Cell: Raw OpenAI streaming
def vanilla_openai_stream(prompt: str):
    stream = client_openai.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()  # newline

vanilla_openai_stream(TEST_PROMPTS["code"])
```

### 1.4 ❌ What's Missing with Vanilla SDKs (Annotation Cell)

```markdown
## Problems with Vanilla SDKs at Scale

| Problem                   | Vanilla OpenAI SDK | Vanilla Anthropic SDK |
|---------------------------|--------------------|-----------------------|
| Automatic failover        | ❌ Manual           | ❌ Manual              |
| Multi-provider routing    | ❌ Not possible     | ❌ Not possible        |
| Semantic caching          | ❌ Not built-in     | ❌ Not built-in        |
| Unified cost tracking     | ❌ Not built-in     | ❌ Not built-in        |
| Rate limit handling       | ❌ Manual retry     | ❌ Manual retry        |
| Observability / tracing   | ❌ External only    | ❌ External only       |
| Budget enforcement        | ❌ Not possible     | ❌ Not possible        |
| MCP tool governance       | ❌ Not possible     | ❌ Not possible        |
| Streaming normalization   | ❌ Per-provider     | ❌ Per-provider        |
```

### 1.5 Manual Fallback — What You'd Have to Write Yourself

```python
# Cell: This is what teams end up writing manually WITHOUT a gateway
# Shown to highlight the problem — gateways solve ALL of this

def naive_manual_fallback(prompt: str) -> str:
    """
    Manual fallback logic teams write themselves.
    Gateways replace this entirely with zero code.
    """
    try:
        response = client_openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as primary_error:
        print(f"⚠️ Primary provider failed: {primary_error}")
        try:
            # Manually switch to Anthropic — different SDK, different format!
            message = client_anthropic.messages.create(
                model=ANTHROPIC_MODEL,
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as fallback_error:
            raise RuntimeError(f"All providers failed: {fallback_error}")
```

---

## 🟠 Section 2: Bifrost Setup & Architecture

### 2.1 Local Bifrost Deployment

```bash
# Markdown cell — show the two ways to start Bifrost

# Option A: NPX (fastest — zero config, starts web UI on port 8080)
npx -y @maximhq/bifrost

# Option B: Docker (production)
docker run -p 8080:8080 -v $(pwd)/data:/app/data maximhq/bifrost
```

### 2.2 Adding API Keys via Web UI

```markdown
## Bifrost Web UI Configuration

After starting Bifrost, open http://localhost:8080

Steps:
1. Navigate to **Providers** tab
2. Add your OpenAI API key  → provider: `openai`
3. Add your Anthropic key   → provider: `anthropic`
4. Optionally add Groq, Mistral, Cohere, Bedrock etc.
5. Navigate to **Virtual Keys** tab to create scoped keys with budgets

Bifrost is now running. No YAML config files required.
```

### 2.3 Bifrost Drop-in Client Setup

```python
# Cell: Bifrost OpenAI drop-in — ONE line change from vanilla
from openai import OpenAI

bifrost_openai = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=f"{BIFROST_BASE_URL}/openai"  # ← Only change from vanilla
)

# Cell: Bifrost Anthropic drop-in — ONE line change from vanilla
import anthropic

bifrost_anthropic = anthropic.Anthropic(
    api_key=ANTHROPIC_API_KEY,
    base_url=f"{BIFROST_BASE_URL}/anthropic"  # ← Only change from vanilla
)

print("✅ Bifrost clients initialized via drop-in base_url change")
```

---

## 🟠 Section 3: Bifrost Feature Showcase

### 3.1 Feature 1 — Basic Completion via Bifrost (Drop-in, Zero Code Change)

```python
# Cell: Bifrost basic completion
def bifrost_basic_call(prompt: str) -> dict:
    start = time.perf_counter()
    response = bifrost_openai.chat.completions.create(
        model=f"openai/{OPENAI_MODEL}",   # provider/model format
        messages=[{"role": "user", "content": prompt}]
    )
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "content":         response.choices[0].message.content,
        "latency_ms":      round(latency_ms, 2),
        "tokens":          response.usage.total_tokens,
        "gateway_headers": dict(response._raw_response.headers)  # inspect Bifrost headers
    }

result = bifrost_basic_call(TEST_PROMPTS["simple"])
print(result)
```

### 3.2 Feature 2 — Automatic Failover / Provider Fallback

```python
# Cell: Bifrost automatic failover via model routing header
# When primary model/provider fails, Bifrost silently routes to backup
# No code changes needed — configured in Web UI or via headers

import httpx

def bifrost_failover_demo(prompt: str) -> dict:
    """
    Demonstrates Bifrost's automatic fallback chain.
    Configure in the Web UI: openai/gpt-4o → anthropic/claude → groq/mixtral
    """
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={
            "Content-Type":            "application/json",
            "x-bifrost-fallback-models": "anthropic/claude-3-5-haiku-20241022,groq/mixtral-8x7b-32768"
        },
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}]
        },
        timeout=30
    )
    data = response.json()
    return {
        "content":          data["choices"][0]["message"]["content"],
        "provider_used":    response.headers.get("x-bifrost-provider", "unknown"),
        "was_fallback":     response.headers.get("x-bifrost-fallback", "false")
    }

# Simulate failure by requesting a non-existent model
def bifrost_failover_forced(prompt: str) -> dict:
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={"Content-Type": "application/json"},
        json={
            "model":    "openai/gpt-99-nonexistent",   # will fail
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "fallbacks": [
                    {"model": f"anthropic/{ANTHROPIC_MODEL}"},
                    {"model": "openai/gpt-3.5-turbo"}
                ]
            }
        },
        timeout=30
    )
    return response.json()
```

### 3.3 Feature 3 — Weighted Load Balancing Across API Keys

```python
# Cell: Load balancing across multiple API keys (same provider)
# Configured in Bifrost Web UI under Providers → Key Groups
# Keys weighted: key1=70%, key2=30% → prevents rate limiting

def bifrost_load_balance_info():
    """
    Bifrost distributes traffic across multiple API keys using weights.
    This is configured in the Web UI — no code change needed.
    The following shows how to verify which key was used via response headers.
    """
    response = bifrost_openai.chat.completions.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": "Hello"}]
    )
    # Bifrost injects key metadata into response headers
    raw_headers = response._raw_response.headers
    print(f"Key slot used: {raw_headers.get('x-bifrost-key-id', 'not exposed')}")
    print(f"Provider:      {raw_headers.get('x-bifrost-provider', 'unknown')}")
```

### 3.4 Feature 4 — Semantic Caching

```python
# Cell: Bifrost semantic caching
# Bifrost uses dual-layer cache: exact hash + vector similarity (Qdrant/Weaviate)

def bifrost_semantic_cache_demo():
    results = {}

    # First call — cache MISS (goes to provider)
    start = time.perf_counter()
    r1 = bifrost_openai.chat.completions.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate1"]}],
        extra_headers={"x-bifrost-cache": "true"}  # enable caching
    )
    results["call_1_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_1_cache_hit"]  = r1._raw_response.headers.get("x-bifrost-cache-status") == "HIT"

    # Second call — semantically similar, should be cache HIT (~5ms vs ~2000ms)
    start = time.perf_counter()
    r2 = bifrost_openai.chat.completions.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate2"]}],
        extra_headers={"x-bifrost-cache": "true"}
    )
    results["call_2_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_2_cache_hit"]  = r2._raw_response.headers.get("x-bifrost-cache-status") == "HIT"
    results["latency_savings_ms"] = results["call_1_latency_ms"] - results["call_2_latency_ms"]

    return results

cache_results = bifrost_semantic_cache_demo()
print(cache_results)
# Expected: call_1 ~2000ms (MISS), call_2 ~5ms (HIT)
```

### 3.5 Feature 5 — Streaming (Unified Across All Providers)

```python
# Cell: Bifrost streaming — same code works for OpenAI and Anthropic
def bifrost_stream(prompt: str, provider_model: str = f"openai/{OPENAI_MODEL}"):
    """
    Bifrost normalizes SSE format across all providers.
    Switch from OpenAI to Anthropic by changing provider_model — zero client code change.
    """
    stream = bifrost_openai.chat.completions.create(
        model=provider_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()

# Same code, different provider — works transparently
print("=== OpenAI via Bifrost ===")
bifrost_stream(TEST_PROMPTS["code"], f"openai/{OPENAI_MODEL}")

print("\n=== Anthropic via Bifrost (same client code!) ===")
bifrost_stream(TEST_PROMPTS["code"], f"anthropic/{ANTHROPIC_MODEL}")
```

### 3.6 Feature 6 — Virtual Keys & Budget Governance

```python
# Cell: Virtual key usage — scoped API access with budget limits
# Virtual keys are created in Bifrost Web UI under Virtual Keys tab
# Each virtual key can have: budget, rate limit, allowed models, expiry

BIFROST_VIRTUAL_KEY = os.getenv("BIFROST_VIRTUAL_KEY")  # Created in Web UI

bifrost_governed = OpenAI(
    api_key=BIFROST_VIRTUAL_KEY,
    base_url=f"{BIFROST_BASE_URL}/openai"
)

def bifrost_virtual_key_demo(prompt: str):
    """
    This request is tracked against the virtual key's budget.
    If budget is exceeded, Bifrost rejects with 429 and custom error message.
    """
    try:
        response = bifrost_governed.chat.completions.create(
            model=f"openai/{OPENAI_MODEL}",
            messages=[{"role": "user", "content": prompt}]
        )
        return {
            "content":        response.choices[0].message.content,
            "budget_used":    response._raw_response.headers.get("x-bifrost-budget-used"),
            "budget_remaining": response._raw_response.headers.get("x-bifrost-budget-remaining")
        }
    except Exception as e:
        return {"error": str(e), "type": "budget_exceeded"}
```

### 3.7 Feature 7 — Observability: Prometheus Metrics

```python
# Cell: Bifrost Prometheus metrics endpoint
def bifrost_get_metrics():
    """
    Bifrost exposes /metrics for Prometheus scraping.
    Also available in Web UI dashboard in real-time.
    """
    response = httpx.get(f"{BIFROST_BASE_URL}/metrics")
    lines = response.text.split("\n")
    # Parse relevant metrics
    metrics = {}
    for line in lines:
        if line.startswith("bifrost_"):
            parts = line.split(" ")
            if len(parts) >= 2:
                metrics[parts[0]] = parts[1]
    return metrics

metrics = bifrost_get_metrics()
print("📊 Bifrost Metrics Sample:")
for k, v in list(metrics.items())[:10]:
    print(f"  {k}: {v}")
```

### 3.8 Feature 8 — OpenTelemetry Tracing

```python
# Cell: Bifrost OpenTelemetry export setup
# Bifrost natively emits OTLP traces — zero instrumentation code needed

OTEL_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")

# No code changes — Bifrost handles this via env var at startup:
# BIFROST_OTEL_ENDPOINT=http://localhost:4317 npx -y @maximhq/bifrost

# Verify a trace exists by making a call and checking Jaeger/Grafana
response = bifrost_openai.chat.completions.create(
    model=f"openai/{OPENAI_MODEL}",
    messages=[{"role": "user", "content": "trace me"}],
    extra_headers={"x-bifrost-trace-id": "notebook-demo-001"}  # custom trace id
)
print(f"Trace ID injected: notebook-demo-001")
print(f"Check Jaeger at http://localhost:16686 for trace")
```

### 3.9 Feature 9 — MCP Gateway (Bifrost as MCP Client + Server)

```python
# Cell: Bifrost MCP Gateway — centralized tool management
# Bifrost acts as both MCP client (calling tools) and MCP server (exposing them)

import httpx

def bifrost_mcp_list_tools():
    """List all MCP tools registered in Bifrost gateway"""
    response = httpx.get(f"{BIFROST_BASE_URL}/mcp/tools")
    return response.json()

def bifrost_mcp_call_with_tools(prompt: str):
    """
    Bifrost routes tool calls through the MCP gateway.
    Code Mode generates TypeScript declarations (saves up to 92% tokens at 500 tools).
    Agent Mode enables autonomous tool execution.
    """
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "mcp": {
                    "enabled":   True,
                    "code_mode": True,   # Token optimization mode
                    "servers":   ["filesystem", "web-search"]  # pre-configured in Web UI
                }
            }
        },
        timeout=60
    )
    return response.json()
```

### 3.10 Feature 10 — Guardrails (Content Safety)

```python
# Cell: Bifrost guardrails — block unsafe outputs before they reach your app
def bifrost_guardrail_demo(prompt: str):
    """
    Bifrost Enterprise integrates with:
    - AWS Bedrock Guardrails
    - Azure Content Safety
    - Patronus AI
    Real-time blocking, compliant output enforcement.
    """
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={"Content-Type": "application/json"},
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "guardrails": {
                    "enabled":    True,
                    "provider":   "aws_bedrock",  # or "azure_content_safety"
                    "on_violation": "block"        # or "warn", "redact"
                }
            }
        }
    )
    data = response.json()
    return {
        "content":          data.get("choices", [{}])[0].get("message", {}).get("content"),
        "guardrail_status": response.headers.get("x-bifrost-guardrail-status"),
        "violation_type":   response.headers.get("x-bifrost-guardrail-violation")
    }
```

### 3.11 Feature 11 — Adaptive Load Balancing (Cluster Mode)

```python
# Cell: Bifrost cluster mode — multiple Bifrost nodes behind a load balancer
# Configured via environment variable at startup
# BIFROST_CLUSTER_NODES=node1:8080,node2:8080,node3:8080

# From client perspective, it's identical — just different base URL
# Bifrost handles health-aware routing between nodes

def bifrost_cluster_info():
    """Retrieve cluster node health from Bifrost"""
    response = httpx.get(f"{BIFROST_BASE_URL}/cluster/health")
    return response.json()
```

### 3.12 Feature 12 — Secret Manager Integration

```python
# Cell: Bifrost vault integration — API keys never in env vars
# Supported: HashiCorp Vault, AWS Secrets Manager, GCP Secret Manager, Azure Key Vault
# Configuration at startup — no application code changes needed

# Example: At Bifrost startup with Vault:
# BIFROST_VAULT_ADDR=https://vault.company.com
# BIFROST_VAULT_TOKEN=hvs.xxx
# BIFROST_VAULT_PATH=secret/ai-gateway/keys

# Keys are rotated automatically without restarting Bifrost
# Virtual keys can be invalidated centrally via the Web UI

print("""
Bifrost Vault Integration (configured at startup):
  - HashiCorp Vault:       BIFROST_VAULT_ADDR + BIFROST_VAULT_TOKEN
  - AWS Secrets Manager:  BIFROST_AWS_SECRET_NAME
  - GCP Secret Manager:   BIFROST_GCP_SECRET_NAME
  - Azure Key Vault:       BIFROST_AZURE_VAULT_NAME

Result: Zero API keys in environment variables or code.
        Automatic rotation without downtime.
""")
```

---

## 🟢 Section 4: Portkey Setup & Architecture

### 4.1 Installation & Client Setup

```python
# Cell: Portkey SDK setup
from portkey_ai import Portkey, PORTKEY_GATEWAY_URL, createHeaders
from openai import OpenAI

# Option A: Portkey SDK (recommended — full feature access)
portkey = Portkey(api_key=PORTKEY_API_KEY)

# Option B: OpenAI SDK drop-in (one line change)
portkey_openai = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=PORTKEY_GATEWAY_URL,            # https://api.portkey.ai/v1
    default_headers=createHeaders(
        provider="openai",
        api_key=PORTKEY_API_KEY
    )
)

# Option C: Self-hosted Portkey gateway
portkey_self_hosted = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="http://localhost:8787/v1",     # local npx @portkey-ai/gateway
    default_headers=createHeaders(provider="openai")
)

print("✅ Portkey clients initialized")
```

### 4.2 Portkey Config Object (Core Concept)

```python
# Cell: Portkey Config — the central routing abstraction
# All features (fallback, load balance, retry, cache, guardrails)
# are configured through a single config JSON passed in headers

PORTKEY_BASE_CONFIG = {
    "retry": {
        "attempts":       3,
        "on_status_codes": [429, 500, 502, 503]
    },
    "request_timeout": 30000,
    "strategy": {
        "mode": "fallback"
    },
    "targets": [
        {
            "provider": "openai",
            "api_key":  OPENAI_API_KEY,
            "override_params": {"model": OPENAI_MODEL}
        },
        {
            "provider": "anthropic",
            "api_key":  ANTHROPIC_API_KEY,
            "override_params": {"model": ANTHROPIC_MODEL, "max_tokens": 512}
        }
    ]
}
```

---

## 🟢 Section 5: Portkey Feature Showcase

### 5.1 Feature 1 — Basic Completion via Portkey

```python
# Cell: Portkey basic completion
def portkey_basic_call(prompt: str) -> dict:
    start = time.perf_counter()
    response = portkey.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY")  # created in Portkey dashboard
    )
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "content":        response.choices[0].message.content,
        "latency_ms":     round(latency_ms, 2),
        "tokens":         response.usage.total_tokens,
        "portkey_log_id": response._raw_response.headers.get("x-portkey-request-id")
    }
```

### 5.2 Feature 2 — Fallback Routing via Config

```python
# Cell: Portkey fallback with config
import json

def portkey_fallback_demo(prompt: str):
    """
    Portkey fallback using nested config strategy.
    Config is passed per-request or set as a saved config in dashboard.
    """
    fallback_config = {
        "strategy": {"mode": "fallback"},
        "targets": [
            {
                "provider":        "openai",
                "api_key":         OPENAI_API_KEY,
                "override_params": {"model": "gpt-99-nonexistent"}  # will fail
            },
            {
                "provider":        "anthropic",
                "api_key":         ANTHROPIC_API_KEY,
                "override_params": {"model": ANTHROPIC_MODEL, "max_tokens": 512}
            }
        ]
    }

    response = portkey_openai.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        extra_headers={
            "x-portkey-config": json.dumps(fallback_config)
        }
    )
    return {
        "content":       response.choices[0].message.content,
        "provider_used": response._raw_response.headers.get("x-portkey-llm-api-provider")
    }
```

### 5.3 Feature 3 — Load Balancing with Weights

```python
# Cell: Portkey weighted load balancing
def portkey_load_balance_demo(prompt: str):
    lb_config = {
        "strategy": {"mode": "loadbalance"},
        "targets": [
            {
                "provider": "openai",
                "api_key":  OPENAI_API_KEY,
                "weight":   0.7,   # 70% of traffic
                "override_params": {"model": OPENAI_MODEL}
            },
            {
                "provider": "anthropic",
                "api_key":  ANTHROPIC_API_KEY,
                "weight":   0.3,   # 30% of traffic
                "override_params": {"model": ANTHROPIC_MODEL, "max_tokens": 512}
            }
        ]
    }

    results = []
    for i in range(5):
        r = portkey_openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            extra_headers={"x-portkey-config": json.dumps(lb_config)}
        )
        provider = r._raw_response.headers.get("x-portkey-llm-api-provider")
        results.append(provider)
    return results  # Should show ~70% openai, ~30% anthropic
```

### 5.4 Feature 4 — Semantic Caching

```python
# Cell: Portkey semantic caching
from portkey_ai import Portkey

portkey_with_cache = Portkey(
    api_key=PORTKEY_API_KEY,
    cache={"mode": "semantic"}  # or "simple" for exact match
)

def portkey_semantic_cache_demo():
    results = {}

    # Call 1 — cache MISS
    start = time.perf_counter()
    r1 = portkey_with_cache.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate1"]}]
    )
    results["call_1_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_1_cache"]      = r1._raw_response.headers.get("x-portkey-cache-status")

    # Call 2 — semantically similar → should HIT cache
    start = time.perf_counter()
    r2 = portkey_with_cache.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate2"]}]
    )
    results["call_2_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_2_cache"]      = r2._raw_response.headers.get("x-portkey-cache-status")

    return results
```

### 5.5 Feature 5 — Streaming (Multi-Provider Normalized)

```python
# Cell: Portkey streaming — normalized across OpenAI and Anthropic
def portkey_stream(prompt: str):
    stream = portkey.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()
```

### 5.6 Feature 6 — Automatic Retry with Exponential Backoff

```python
# Cell: Portkey retry — automatic, configurable, per-request
portkey_with_retry = Portkey(
    api_key=PORTKEY_API_KEY,
    retry={"attempts": 5, "on_status_codes": [429, 500, 502]}
)

def portkey_retry_demo(prompt: str):
    response = portkey_with_retry.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": prompt}]
    )
    return {
        "content":       response.choices[0].message.content,
        "retry_attempts": response._raw_response.headers.get("x-portkey-retry-attempt-count")
    }
```

### 5.7 Feature 7 — Virtual Keys (Scoped Access + Budget)

```python
# Cell: Portkey virtual keys — scoped per team/project
# Virtual keys are created in the Portkey dashboard (app.portkey.ai)
# Each has: spending limits, rate limits, allowed models, expiry

PORTKEY_TEAM_A_KEY = os.getenv("PORTKEY_TEAM_A_VIRTUAL_KEY")
PORTKEY_TEAM_B_KEY = os.getenv("PORTKEY_TEAM_B_VIRTUAL_KEY")

portkey_team_a = Portkey(api_key=PORTKEY_API_KEY, virtual_key=PORTKEY_TEAM_A_KEY)
portkey_team_b = Portkey(api_key=PORTKEY_API_KEY, virtual_key=PORTKEY_TEAM_B_KEY)

# Each team's spend tracked independently in Portkey dashboard
def portkey_multi_tenant_demo(prompt: str):
    r_a = portkey_team_a.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": f"[Team A] {prompt}"}]
    )
    r_b = portkey_team_b.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": f"[Team B] {prompt}"}]
    )
    return {
        "team_a": r_a.choices[0].message.content[:100],
        "team_b": r_b.choices[0].message.content[:100]
    }
```

### 5.8 Feature 8 — Metadata & Tracing

```python
# Cell: Portkey metadata — attach custom metadata to every request
# Visible in Portkey dashboard logs — filter by user, session, feature, etc.

portkey_with_meta = Portkey(
    api_key=PORTKEY_API_KEY,
    metadata={
        "_user":    "paul@krishai.com",
        "session":  "notebook-demo-001",
        "feature":  "rag-pipeline",
        "env":      "development"
    }
)

def portkey_metadata_demo(prompt: str):
    response = portkey_with_meta.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": prompt}]
    )
    return {
        "content":        response.choices[0].message.content,
        "log_id":         response._raw_response.headers.get("x-portkey-request-id"),
        "note":           "Find this request in Portkey dashboard by filtering _user=paul@krishai.com"
    }
```

### 5.9 Feature 9 — Prompt Management (Portkey Prompt Registry)

```python
# Cell: Portkey Prompt Registry — version-controlled, testable prompts
# Prompts are managed in Portkey dashboard → Prompts tab
# Can be A/B tested, versioned, and deployed without code changes

def portkey_prompt_registry_demo():
    """
    Prompts stored in Portkey registry, fetched and rendered at request time.
    Variables can be injected at call time.
    """
    response = portkey.prompts.completions.create(
        prompt_id="prompt_rag_system_v2",   # created in Portkey dashboard
        variables={
            "context":   "RAG retrieved documents content here...",
            "question":  "What are the key findings?",
            "user_name": "Paul"
        }
    )
    return response.choices[0].message.content
```

### 5.10 Feature 10 — Guardrails (50+ Built-in)

```python
# Cell: Portkey guardrails — 50+ pre-built checks
# Available: PII detection, toxicity, jailbreak detection, topic restriction, etc.

portkey_with_guardrails = Portkey(
    api_key=PORTKEY_API_KEY,
    # Guardrails configured in Portkey dashboard → Guardrails tab
    # Applied via config or per-request header
)

def portkey_guardrail_demo(prompt: str):
    response = portkey_with_guardrails.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": prompt}],
        extra_headers={
            "x-portkey-guardrails": "pii-detection,toxicity-check"
        }
    )
    return {
        "content":          response.choices[0].message.content,
        "guardrail_status": response._raw_response.headers.get("x-portkey-guardrail-result")
    }
```

### 5.11 Feature 11 — MCP Gateway (Portkey)

```python
# Cell: Portkey MCP Gateway — centralized MCP server management
# Configure MCP servers in Portkey dashboard → MCP Gateway tab

def portkey_mcp_demo(prompt: str):
    """
    Portkey MCP Gateway centralizes auth, access control, and observability
    for all MCP tool calls made by AI agents.
    """
    response = portkey.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": prompt}],
        extra_headers={
            "x-portkey-mcp-servers": "filesystem,web-search,database"
        }
    )
    return response
```

### 5.12 Feature 12 — Multimodal (Vision + Audio + Image Gen)

```python
# Cell: Portkey multimodal — vision, audio, image generation
# Portkey supports all modalities; Bifrost is currently text-only

import base64

def portkey_vision_demo(image_path: str, question: str):
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    response = portkey.chat.completions.create(
        model="gpt-4o",
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}},
                {"type": "text",      "text": question}
            ]
        }]
    )
    return response.choices[0].message.content

def portkey_tts_demo(text: str):
    response = portkey.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    return response  # stream to file

def portkey_image_gen_demo(prompt: str):
    response = portkey.images.generate(
        model="dall-e-3",
        prompt=prompt,
        n=1,
        size="1024x1024"
    )
    return response.data[0].url
```

### 5.13 Feature 13 — Agent Framework Integration (LangChain, CrewAI)

```python
# Cell: Portkey + LangChain integration
from langchain_openai import ChatOpenAI

langchain_via_portkey = ChatOpenAI(
    api_key=OPENAI_API_KEY,
    base_url=PORTKEY_GATEWAY_URL,
    default_headers=createHeaders(
        provider="openai",
        api_key=PORTKEY_API_KEY,
        metadata={"framework": "langchain", "agent": "rag-agent"}
    ),
    model=OPENAI_MODEL
)

def portkey_langchain_demo(prompt: str):
    from langchain_core.messages import HumanMessage
    response = langchain_via_portkey.invoke([HumanMessage(content=prompt)])
    return response.content
```

---

## 📊 Section 6: Direct Feature-by-Feature Comparison

### 6.1 Comprehensive Feature Matrix

```python
# Cell: Build comparison dataframe
import pandas as pd

feature_matrix = {
    "Feature": [
        "Drop-in SDK Replacement",
        "Provider Coverage",
        "Automatic Failover",
        "Semantic Caching",
        "Load Balancing",
        "Streaming Normalization",
        "Virtual Keys + Budgets",
        "MCP Gateway",
        "Guardrails",
        "Observability (built-in)",
        "Multimodal Support",
        "Prompt Management",
        "Agent Framework Integration",
        "Self-Hosted Option",
        "Managed Cloud Option",
        "Secret Manager Integration",
        "Cluster / HA Mode",
        "Language",
        "License",
        "GitHub Stars (Apr 2026)",
    ],
    "Vanilla SDK": [
        "N/A", "1 per SDK", "❌", "❌", "❌",
        "❌", "❌", "❌", "❌", "❌",
        "Partial", "❌", "❌", "N/A", "N/A",
        "❌", "❌", "Python/Node", "N/A", "N/A"
    ],
    "Bifrost": [
        "✅ (base_url change)",
        "20+ providers",
        "✅ Auto",
        "✅ Dual-layer (exact + vector)",
        "✅ Weighted",
        "✅ All providers → OpenAI format",
        "✅",
        "✅ (Code Mode, Agent Mode)",
        "✅ (Enterprise: AWS/Azure/Patronus)",
        "✅ Prometheus + OTLP built-in",
        "❌ Text only",
        "❌",
        "Partial (LangChain)",
        "✅ Self-hosted only",
        "❌",
        "✅ Vault/AWS/GCP/Azure",
        "✅ Cluster mode",
        "Go",
        "Apache 2.0",
        "~2.3k ⭐"
    ],
    "Portkey": [
        "✅ (base_url change)",
        "200+ providers",
        "✅ Auto via config",
        "✅ Simple + Semantic",
        "✅ Weighted via config",
        "✅ All providers → OpenAI format",
        "✅",
        "✅ (MCP Gateway)",
        "✅ 50+ built-in guardrails",
        "✅ Dashboard + Langfuse + Datadog",
        "✅ Vision, Audio, Image Gen",
        "✅ Prompt Registry + A/B",
        "✅ LangChain, CrewAI, PydanticAI",
        "✅ Self-hosted (npx/Docker)",
        "✅ Portkey Cloud",
        "Partially (via cloud)",
        "Via cloud (managed)",
        "TypeScript",
        "MIT",
        "~11.4k ⭐"
    ]
}

df = pd.DataFrame(feature_matrix)
df.set_index("Feature", inplace=True)
df
```

---

## ⚡ Section 7: Performance Benchmarks

### 7.1 Latency Overhead Measurement

```python
# Cell: Controlled latency benchmark — N calls per provider, measure overhead
import statistics
import asyncio

N_CALLS = 20
BENCHMARK_PROMPT = "Reply with exactly one word: Hello"

def benchmark_latencies(call_fn, label: str, n: int = N_CALLS) -> dict:
    latencies = []
    for _ in range(n):
        start = time.perf_counter()
        call_fn(BENCHMARK_PROMPT)
        latencies.append((time.perf_counter() - start) * 1000)
    return {
        "label":    label,
        "n":        n,
        "mean_ms":  round(statistics.mean(latencies), 2),
        "p50_ms":   round(statistics.median(latencies), 2),
        "p95_ms":   round(sorted(latencies)[int(n * 0.95)], 2),
        "p99_ms":   round(sorted(latencies)[int(n * 0.99)], 2),
        "min_ms":   round(min(latencies), 2),
        "max_ms":   round(max(latencies), 2),
    }

results = [
    benchmark_latencies(vanilla_openai_call,  "Vanilla OpenAI SDK"),
    benchmark_latencies(bifrost_basic_call,   "Bifrost → OpenAI"),
    benchmark_latencies(portkey_basic_call,   "Portkey → OpenAI"),
]

benchmark_df = pd.DataFrame(results).set_index("label")
print(benchmark_df)
```

### 7.2 Latency Visualization

```python
# Cell: Box plot of latency distributions
import matplotlib.pyplot as plt
import seaborn as sns

# Collect raw latency arrays for each provider
def collect_latencies(call_fn, n=N_CALLS):
    lats = []
    for _ in range(n):
        start = time.perf_counter()
        call_fn(BENCHMARK_PROMPT)
        lats.append((time.perf_counter() - start) * 1000)
    return lats

raw_data = {
    "Vanilla OpenAI SDK": collect_latencies(vanilla_openai_call),
    "Bifrost → OpenAI":   collect_latencies(bifrost_basic_call),
    "Portkey → OpenAI":   collect_latencies(portkey_basic_call),
}

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("LLM Gateway Latency Comparison (ms)", fontsize=14)

# Box plot
plot_df = pd.DataFrame(raw_data)
plot_df.boxplot(ax=axes[0])
axes[0].set_title("Latency Distribution (Box Plot)")
axes[0].set_ylabel("Latency (ms)")
axes[0].tick_params(axis="x", rotation=20)

# Mean bar chart
means = {k: statistics.mean(v) for k, v in raw_data.items()}
axes[1].bar(means.keys(), means.values(), color=["#2196F3", "#FF9800", "#4CAF50"])
axes[1].set_title("Mean End-to-End Latency (ms)")
axes[1].set_ylabel("Mean Latency (ms)")
axes[1].tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("latency_comparison.png", dpi=150)
plt.show()
```

---

## 💰 Section 8: Cost Analysis & Caching Savings

### 8.1 Token Cost Calculator

```python
# Cell: Cost comparison with and without semantic caching
PRICING = {
    "gpt-4o-mini": {"input": 0.00015, "output": 0.00060},  # per 1K tokens
    "gpt-4o":      {"input": 0.0025,  "output": 0.01000},
}

def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    p = PRICING.get(model, PRICING["gpt-4o-mini"])
    return (input_tokens / 1000 * p["input"]) + (output_tokens / 1000 * p["output"])

def cost_analysis_with_caching(
    n_requests:    int   = 1000,
    cache_hit_rate: float = 0.40,
    avg_input_tokens: int = 150,
    avg_output_tokens: int = 200,
    model: str = "gpt-4o-mini"
):
    no_cache_cost = n_requests * estimate_cost(model, avg_input_tokens, avg_output_tokens)
    cache_misses  = int(n_requests * (1 - cache_hit_rate))
    with_cache_cost = cache_misses * estimate_cost(model, avg_input_tokens, avg_output_tokens)
    savings = no_cache_cost - with_cache_cost

    return {
        "total_requests":    n_requests,
        "cache_hit_rate":    f"{cache_hit_rate*100:.0f}%",
        "no_cache_cost_usd": round(no_cache_cost, 4),
        "cached_cost_usd":   round(with_cache_cost, 4),
        "savings_usd":       round(savings, 4),
        "savings_pct":       f"{(savings/no_cache_cost)*100:.1f}%"
    }

print(pd.DataFrame([
    cost_analysis_with_caching(1000,  0.30),
    cost_analysis_with_caching(10000, 0.40),
    cost_analysis_with_caching(50000, 0.50),
]).to_string(index=False))
```

---

## 🤖 Section 9: Agentic Workflows & MCP Gateway Comparison

### 9.1 ReACT Agent — Vanilla vs Gateway

```python
# Cell: ReACT agent WITHOUT gateway — manual tool routing, no observability
def vanilla_react_agent(user_query: str, tools: list):
    """
    Vanilla OpenAI function calling — no gateway.
    Problems: no cost tracking, no failover if OpenAI is down,
    no audit log of tool calls, no token optimization.
    """
    response = client_openai.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": user_query}],
        tools=tools,
        tool_choice="auto"
    )
    return response

# Cell: ReACT agent WITH Bifrost MCP Gateway — centralized, governed
def bifrost_react_agent(user_query: str):
    """
    Bifrost MCP Gateway: tools auto-discovered from registered MCP servers.
    Code Mode reduces token usage 50-92% at scale.
    All tool calls logged, governed, and observable.
    """
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        json={
            "model":    f"openai/gpt-4o",
            "messages": [{"role": "user", "content": user_query}],
            "bifrost": {
                "mcp": {
                    "enabled":    True,
                    "code_mode":  True,
                    "agent_mode": True,
                    "servers":    ["filesystem", "web-search"]
                }
            }
        },
        timeout=120
    )
    return response.json()

# Cell: ReACT agent WITH Portkey MCP Gateway
def portkey_react_agent(user_query: str):
    """
    Portkey MCP Gateway: centralized auth, observability, PII redaction on tool outputs.
    """
    response = portkey.chat.completions.create(
        model="gpt-4o",
        virtual_key=os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY"),
        messages=[{"role": "user", "content": user_query}],
        extra_headers={
            "x-portkey-mcp-servers": "filesystem,web-search,database",
            "x-portkey-guardrails":  "pii-detection"
        }
    )
    return response
```

---

## 🏆 Section 10: Verdict & Decision Matrix

### 10.1 Summary Decision Table

```python
# Cell: Final verdict table
verdict_data = {
    "Scenario": [
        "Solo developer / prototyping",
        "Python-heavy team, 100+ providers needed",
        "High-throughput >500 RPS, latency-critical",
        "Enterprise RAG, need self-hosted + VPC",
        "Multimodal pipelines (vision/audio/image)",
        "Multi-agent systems + MCP governance",
        "Need prompt A/B testing + registry",
        "Agentic + Claude Code / Cursor integration",
        "Regulated industries (HIPAA, SOC2)",
    ],
    "Recommendation": [
        "Vanilla SDK or OpenRouter",
        "LiteLLM (100+ providers) — with caution post March 2026 incident",
        "Bifrost ✅ (11µs overhead, Go architecture)",
        "Bifrost ✅ (self-hosted, Vault integration, cluster mode)",
        "Portkey ✅ (vision, audio, image gen — Bifrost is text-only)",
        "Both viable — Bifrost Code Mode saves 50-92% tokens",
        "Portkey ✅ (Prompt Registry + A/B testing — Bifrost lacks this)",
        "Both ✅ — Bifrost & Portkey both integrate with Claude Code",
        "Portkey ✅ (50+ guardrails, Langfuse + Datadog integration)",
    ],
    "Why": [
        "Overhead not worth it for <100 RPS",
        "Widest provider catalog — 100+ vs Bifrost 20 / Portkey 200",
        "Go goroutines beat Python GIL; compiled binary = no interpreter tax",
        "Apache 2.0, single binary, HashiCorp Vault, in-VPC deployment",
        "Portkey is the only gateway with native multimodal across all modalities",
        "Bifrost Code Mode: TypeScript declarations instead of raw JSON tool defs",
        "Portkey Prompt Registry enables version-controlled, testable prompts",
        "Both gateways integrate as MCP servers for coding agents",
        "Portkey has 50+ built-in guardrails vs Bifrost Enterprise add-on",
    ]
}

verdict_df = pd.DataFrame(verdict_data)
print(verdict_df.to_string(index=False))
```

### 10.2 Closing Visualization — Spider/Radar Chart

```python
# Cell: Radar chart comparing all three options
import numpy as np
import matplotlib.pyplot as plt

categories = [
    "Performance",
    "Provider Coverage",
    "Caching",
    "Observability",
    "MCP / Agents",
    "Multimodal",
    "Prompt Mgmt",
    "Ease of Setup",
    "OSS Maturity",
    "Enterprise Governance"
]

scores = {
    "Vanilla SDK": [5, 1, 1, 1, 1, 3, 1, 5, 5, 1],
    "Bifrost":     [9, 5, 9, 8, 8, 2, 3, 8, 5, 8],
    "Portkey":     [7, 9, 8, 9, 7, 9, 9, 8, 9, 8],
}

N = len(categories)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
angles += angles[:1]

fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
colors = {"Vanilla SDK": "#aaaaaa", "Bifrost": "#FF9800", "Portkey": "#4CAF50"}

for label, vals in scores.items():
    vals += vals[:1]
    ax.plot(angles, vals, "o-", linewidth=2, label=label, color=colors[label])
    ax.fill(angles, vals, alpha=0.12, color=colors[label])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, size=10)
ax.set_ylim(0, 10)
ax.set_title("LLM Gateway Feature Comparison\n(Score out of 10)", size=13, pad=20)
ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))

plt.tight_layout()
plt.savefig("gateway_radar_chart.png", dpi=150)
plt.show()
```

---

## 📋 Claude Code Handoff Instructions

> **Pass this entire file to Claude Code with the following prompt:**

```
Read the entire llm_gateway_comparison_notebook_plan.md file and generate a complete,
runnable Jupyter Notebook (.ipynb) with the following requirements:

1. Every section and subsection in the plan becomes a full notebook cell
2. All code snippets are complete — fill in any missing imports, error handling,
   and helper logic while preserving the structure and intent of each snippet
3. Add Rich-formatted print output cells after each major demo to display results cleanly
4. Add markdown explanation cells before each section explaining what it demonstrates
   and what to look for in the output
5. Add a `%%time` magic cell at the top of all benchmark cells
6. All visualizations must be rendered inline (matplotlib inline backend)
7. All async functions must be properly wrapped with asyncio.run() for notebook compatibility
8. Add a Table of Contents cell at the top that links to all sections
9. Use Python 3.12+ syntax throughout
10. Pinned library versions: openai==1.75.0, anthropic==0.49.0, portkey-ai==1.12.0
11. The final cell should export the benchmark results to a CSV file for reproducibility
```

---

## 📁 Recommended File Outputs from the Notebook

| File | Content |
|---|---|
| `llm_gateway_comparison.ipynb` | The full notebook |
| `latency_comparison.png` | Box plot + bar chart of latency |
| `gateway_radar_chart.png` | Radar/spider chart |
| `benchmark_results.csv` | Raw latency data for all providers |
| `cost_analysis.csv` | Cost savings projection with caching |
| `.env.example` | Template for required environment variables |

---

*Plan Version: 1.0 | April 2026 | Designed for Claude Code full generation*
