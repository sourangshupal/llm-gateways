import json
import nbformat


def md(source):
    return nbformat.v4.new_markdown_cell(source)


def code(source, metadata=None):
    cell = nbformat.v4.new_code_cell(source)
    if metadata:
        cell.metadata = {**cell.metadata, **metadata}
    return cell


def build_notebook():
    nb = nbformat.v4.new_notebook()
    nb.metadata.update({
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.12.0"
        }
    })

    cells = []

    # ===========================================================================
    # TABLE OF CONTENTS
    # ===========================================================================
    cells.append(md("""# LLM Gateway Comparison: Vanilla SDK vs Bifrost vs Portkey
### Full Feature Showcase | Production-Grade Reference Notebook

---

**Purpose:** A structured, feature-by-feature comparison of:
- **Vanilla SDKs** (OpenAI + Anthropic — raw, no gateway)
- **Bifrost** (Go-based, open-source AI gateway by Maxim AI)
- **Portkey** (TypeScript-based, open-source AI gateway)

**Prerequisites:**
1. Python 3.12+
2. Copy `.env.example` to `.env` and fill in your API keys
3. Start Bifrost locally: `npx -y @maximhq/bifrost`
4. Run cells top-to-bottom

---

## Table of Contents

- [Section 0: Environment Setup & Prerequisites](#section-0)
- [Section 1: Baseline — Vanilla OpenAI & Anthropic SDK](#section-1)
- [Section 2: Bifrost Setup & Architecture](#section-2)
- [Section 3: Bifrost Feature Showcase](#section-3)
- [Section 4: Portkey Setup & Architecture](#section-4)
- [Section 5: Portkey Feature Showcase](#section-5)
- [Section 6: Direct Feature-by-Feature Comparison](#section-6)
- [Section 7: Performance Benchmarks](#section-7)
- [Section 8: Cost Analysis & Semantic Caching Savings](#section-8)
- [Section 9: Agentic Workflows & MCP Gateway Comparison](#section-9)
- [Section 10: Verdict & Decision Matrix](#section-10)

> **Note:** This notebook uses **OpenAI SDK v2.x** (Chat Completions API with `with_raw_response` for header access), **Portkey SDK v2.x**, and **Anthropic SDK v0.90+**.

---

"""))

    # ===========================================================================
    # SECTION 0: ENVIRONMENT SETUP
    # ===========================================================================
    cells.append(md("""---
<a id="section-0"></a>
## Section 0: Environment Setup & Prerequisites
"""))

    # 0.1 Install dependencies
    cells.append(code(
        "%%capture\n"
        "# Install all dependencies (updated April 2026 versions)\n"
        "# Run this cell first — %%capture suppresses verbose pip output\n"
        "!pip install openai anthropic portkey-ai httpx pandas matplotlib seaborn rich python-dotenv tqdm ipywidgets langchain-openai numpy --quiet"
    ))

    cells.append(md("### 0.2 Load Environment Variables & SDK Version Verification"))

    cells.append(code("""from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
PORTKEY_API_KEY   = os.getenv("PORTKEY_API_KEY")
PORTKEY_OPENAI_VIRTUAL_KEY = os.getenv("PORTKEY_OPENAI_VIRTUAL_KEY", "")
PORTKEY_TEAM_A_VIRTUAL_KEY = os.getenv("PORTKEY_TEAM_A_VIRTUAL_KEY", "")
PORTKEY_TEAM_B_VIRTUAL_KEY = os.getenv("PORTKEY_TEAM_B_VIRTUAL_KEY", "")
BIFROST_BASE_URL  = os.getenv("BIFROST_BASE_URL", "http://localhost:8080")
BIFROST_VIRTUAL_KEY = os.getenv("BIFROST_VIRTUAL_KEY", "")

assert OPENAI_API_KEY,    "Missing OPENAI_API_KEY — set it in .env"
assert ANTHROPIC_API_KEY, "Missing ANTHROPIC_API_KEY — set it in .env"
assert PORTKEY_API_KEY,   "Missing PORTKEY_API_KEY — set it in .env"

print("All required environment variables loaded successfully")"""))

    cells.append(code("""import importlib.metadata

sdk_versions = {
    "openai":       importlib.metadata.version("openai"),
    "anthropic":     importlib.metadata.version("anthropic"),
    "portkey-ai":    importlib.metadata.version("portkey-ai"),
    "httpx":         importlib.metadata.version("httpx"),
    "pandas":        importlib.metadata.version("pandas"),
    "matplotlib":    importlib.metadata.version("matplotlib"),
    "numpy":         importlib.metadata.version("numpy"),
}
print("SDK Versions:")
for pkg, ver in sdk_versions.items():
    print(f"  {pkg:16s} {ver}")"""))

    cells.append(md("### 0.3 Gateway Health Checks"))

    cells.append(code("""import httpx

def check_bifrost_health():
    try:
        r = httpx.get(f"{BIFROST_BASE_URL}/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

def check_portkey_health():
    try:
        r = httpx.get("https://api.portkey.ai/v1/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

bifrost_ok = check_bifrost_health()
portkey_ok  = check_portkey_health()
print(f"Bifrost: {'Online' if bifrost_ok else 'Offline — run: npx -y @maximhq/bifrost'}")
print(f"Portkey:  {'Online' if portkey_ok else 'Offline'}")

if not bifrost_ok:
    print("WARNING: Bifrost is offline. Sections 2-3 will fail. Start it with: npx -y @maximhq/bifrost")"""))

    cells.append(md("### 0.4 Shared Test Prompts & Models"))

    cells.append(code("""TEST_PROMPTS = {
    "simple":     "What is the capital of France?",
    "reasoning":  "Explain the difference between RAG and fine-tuning in 3 bullet points.",
    "code":       "Write a Python function that validates an email address using regex.",
    "long_form":  "Write a detailed explanation of transformer attention mechanisms.",
    "duplicate1": "What is LangChain used for?",
    "duplicate2": "What is LangChain primarily used for?"
}

OPENAI_MODEL    = "gpt-4o-mini"
ANTHROPIC_MODEL = "claude-3-5-haiku-20241022"
FALLBACK_MODEL  = "gpt-4o-mini"

import time
import statistics
import asyncio

print(f"OpenAI model:    {OPENAI_MODEL}")
print(f"Anthropic model:  {ANTHROPIC_MODEL}")
print(f"Fallback model:   {FALLBACK_MODEL}")"""))

    # ===========================================================================
    # SECTION 1: VANILLA SDK BASELINE
    # ===========================================================================
    cells.append(md("""---
<a id="section-1"></a>
## Section 1: Baseline — Vanilla OpenAI & Anthropic SDK

> **Goal:** Establish the raw baseline. Show what developers do WITHOUT any gateway —
> highlighting all the problems this creates at scale.
>
> **Note:** This notebook uses OpenAI SDK v2.x. The Chat Completions API is still fully supported.
> To access response headers, we use `with_raw_response` instead of the deprecated `_raw_response` attribute.
"""))

    cells.append(md("### 1.1 Vanilla OpenAI SDK — Basic Chat Completion"))

    cells.append(code("""from openai import OpenAI

client_openai = OpenAI(api_key=OPENAI_API_KEY)

def vanilla_openai_call(prompt: str) -> dict:
    start = time.perf_counter()
    raw = client_openai.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    latency_ms = (time.perf_counter() - start) * 1000
    response = raw.parse()
    return {
        "content":    response.choices[0].message.content,
        "latency_ms": round(latency_ms, 2),
        "tokens":     response.usage.total_tokens,
        "cost_usd":   None
    }

result = vanilla_openai_call(TEST_PROMPTS["simple"])
print(result)"""))

    cells.append(md("### 1.2 Vanilla Anthropic SDK — Basic Chat Completion"))

    cells.append(code("""import anthropic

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
print(result)"""))

    cells.append(md("### 1.3 Vanilla Streaming — OpenAI"))

    cells.append(code("""def vanilla_openai_stream(prompt: str):
    stream = client_openai.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()

vanilla_openai_stream(TEST_PROMPTS["code"])"""))

    cells.append(md("""### 1.4 What's Missing with Vanilla SDKs

| Problem                   | Vanilla OpenAI SDK | Vanilla Anthropic SDK |
|---------------------------|--------------------|-----------------------|
| Automatic failover        | Manual             | Manual                |
| Multi-provider routing    | Not possible       | Not possible          |
| Semantic caching          | Not built-in       | Not built-in          |
| Unified cost tracking     | Not built-in       | Not built-in          |
| Rate limit handling       | Manual retry       | Manual retry          |
| Observability / tracing   | External only      | External only         |
| Budget enforcement        | Not possible       | Not possible          |
| MCP tool governance       | Not possible       | Not possible          |
| Streaming normalization   | Per-provider        | Per-provider          |
"""))

    cells.append(md("### 1.5 Manual Fallback — What You'd Have to Write Yourself"))

    cells.append(code("""def naive_manual_fallback(prompt: str) -> str:
    \"\"\"
    Manual fallback logic teams write themselves.
    Gateways replace this entirely with zero code.
    \"\"\"
    try:
        response = client_openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as primary_error:
        print(f"Primary provider failed: {primary_error}")
        try:
            message = client_anthropic.messages.create(
                model=ANTHROPIC_MODEL,
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        except Exception as fallback_error:
            raise RuntimeError(f"All providers failed: {fallback_error}")"""))

    # ===========================================================================
    # SECTION 2: BIFROST SETUP
    # ===========================================================================
    cells.append(md("""---
<a id="section-2"></a>
## Section 2: Bifrost Setup & Architecture

> **Bifrost** is a Go-based, open-source AI gateway by Maxim AI.
> It provides failover, load balancing, semantic caching, virtual keys, MCP gateway,
> and observability — all via a local self-hosted binary.
"""))

    cells.append(md("""### 2.1 Local Bifrost Deployment

Start Bifrost with one of these commands:

**Option A: NPX (fastest — zero config, starts web UI on port 8080)**
```bash
npx -y @maximhq/bifrost
```

**Option B: Docker (production)**
```bash
docker run -p 8080:8080 -v $(pwd)/data:/app/data maximhq/bifrost
```
"""))

    cells.append(md("""### 2.2 Adding API Keys via Web UI

After starting Bifrost, open http://localhost:8080

1. Navigate to **Providers** tab
2. Add your OpenAI API key  -> provider: `openai`
3. Add your Anthropic key   -> provider: `anthropic`
4. Optionally add Groq, Mistral, Cohere, Bedrock etc.
5. Navigate to **Virtual Keys** tab to create scoped keys with budgets

Bifrost is now running. No YAML config files required.
"""))

    cells.append(md("### 2.3 Bifrost Drop-in Client Setup"))

    cells.append(code("""from openai import OpenAI

bifrost_openai = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=f"{BIFROST_BASE_URL}/openai"
)

import anthropic

bifrost_anthropic = anthropic.Anthropic(
    api_key=ANTHROPIC_API_KEY,
    base_url=f"{BIFROST_BASE_URL}/anthropic"
)

print("Bifrost clients initialized via drop-in base_url change")"""))

    # ===========================================================================
    # SECTION 3: BIFROST FEATURE SHOWCASE
    # ===========================================================================
    cells.append(md("""---
<a id="section-3"></a>
## Section 3: Bifrost Feature Showcase
"""))

    # 3.1 Basic Completion
    cells.append(md("### 3.1 Feature 1 — Basic Completion via Bifrost (Drop-in, Zero Code Change)"))

    cells.append(code("""def bifrost_basic_call(prompt: str) -> dict:
    start = time.perf_counter()
    raw = bifrost_openai.chat.completions.with_raw_response.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": prompt}]
    )
    latency_ms = (time.perf_counter() - start) * 1000
    response = raw.parse()
    return {
        "content":         response.choices[0].message.content,
        "latency_ms":       round(latency_ms, 2),
        "tokens":           response.usage.total_tokens,
        "gateway_headers":  dict(raw.headers)
    }

result = bifrost_basic_call(TEST_PROMPTS["simple"])
print(result)"""))

    # 3.2 Failover
    cells.append(md("### 3.2 Feature 2 — Automatic Failover / Provider Fallback"))

    cells.append(code("""def bifrost_failover_demo(prompt: str) -> dict:
    \"\"\"
    Demonstrates Bifrost's automatic fallback chain.
    Configure in the Web UI: openai/gpt-4o -> anthropic/claude -> groq/mixtral
    \"\"\"
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={
            "Content-Type": "application/json",
            "x-bifrost-fallback-models": f"anthropic/{ANTHROPIC_MODEL},openai/{FALLBACK_MODEL}"
        },
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}]
        },
        timeout=30
    )
    data = response.json()
    return {
        "content":        data.get("choices", [{}])[0].get("message", {}).get("content", str(data)),
        "provider_used":  response.headers.get("x-bifrost-provider", "unknown"),
        "was_fallback":   response.headers.get("x-bifrost-fallback", "false")
    }

def bifrost_failover_forced(prompt: str) -> dict:
    \"\"\"Force a failover by requesting a non-existent model.\"\"\"
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={"Content-Type": "application/json"},
        json={
            "model":    "openai/gpt-99-nonexistent",
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "fallbacks": [
                    {"model": f"anthropic/{ANTHROPIC_MODEL}"},
                    {"model": f"openai/{FALLBACK_MODEL}"}
                ]
            }
        },
        timeout=30
    )
    return response.json()"""))

    # 3.3 Load Balancing
    cells.append(md("### 3.3 Feature 3 — Weighted Load Balancing Across API Keys"))

    cells.append(code("""def bifrost_load_balance_info():
    \"\"\"
    Bifrost distributes traffic across multiple API keys using weights.
    Configured in the Web UI. The response headers indicate which key was used.
    \"\"\"
    raw = bifrost_openai.chat.completions.with_raw_response.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": "Hello"}]
    )
    response = raw.parse()
    headers = dict(raw.headers)
    print(f"Key slot used: {headers.get('x-bifrost-key-id', 'not exposed')}")
    print(f"Provider:      {headers.get('x-bifrost-provider', 'unknown')}")"""))

    # 3.4 Semantic Caching
    cells.append(md("### 3.4 Feature 4 — Semantic Caching"))

    cells.append(code("""def bifrost_semantic_cache_demo():
    \"\"\"
    Bifrost uses dual-layer cache: exact hash + vector similarity (Qdrant/Weaviate).
    Call 1 = cache MISS (goes to provider), Call 2 = cache HIT (~5ms vs ~2000ms).
    \"\"\"
    results = {}

    start = time.perf_counter()
    raw1 = bifrost_openai.chat.completions.with_raw_response.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate1"]}],
        extra_headers={"x-bifrost-cache": "true"}
    )
    _ = raw1.parse()
    results["call_1_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_1_cache_hit"]  = raw1.headers.get("x-bifrost-cache-status") == "HIT"

    start = time.perf_counter()
    raw2 = bifrost_openai.chat.completions.with_raw_response.create(
        model=f"openai/{OPENAI_MODEL}",
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate2"]}],
        extra_headers={"x-bifrost-cache": "true"}
    )
    _ = raw2.parse()
    results["call_2_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_2_cache_hit"]  = raw2.headers.get("x-bifrost-cache-status") == "HIT"
    results["latency_savings_ms"] = results["call_1_latency_ms"] - results["call_2_latency_ms"]

    return results

cache_results = bifrost_semantic_cache_demo()
print(cache_results)"""))

    # 3.5 Streaming
    cells.append(md("### 3.5 Feature 5 — Streaming (Unified Across All Providers)"))

    cells.append(code("""def bifrost_stream(prompt: str, provider_model: str = f"openai/{OPENAI_MODEL}"):
    \"\"\"
    Bifrost normalizes SSE format across all providers.
    Switch from OpenAI to Anthropic by changing provider_model — zero client code change.
    \"\"\"
    stream = bifrost_openai.chat.completions.create(
        model=provider_model,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()

print("=== OpenAI via Bifrost ===")
bifrost_stream(TEST_PROMPTS["code"], f"openai/{OPENAI_MODEL}")

print("\\n=== Anthropic via Bifrost (same client code!) ===")
bifrost_stream(TEST_PROMPTS["code"], f"anthropic/{ANTHROPIC_MODEL}")"""))

    # 3.6 Virtual Keys
    cells.append(md("### 3.6 Feature 6 — Virtual Keys & Budget Governance"))

    cells.append(code("""BIFROST_VIRTUAL_KEY = os.getenv("BIFROST_VIRTUAL_KEY")

if BIFROST_VIRTUAL_KEY:
    bifrost_governed = OpenAI(
        api_key=BIFROST_VIRTUAL_KEY,
        base_url=f"{BIFROST_BASE_URL}/openai"
    )

    def bifrost_virtual_key_demo(prompt: str):
        \"\"\"
        This request is tracked against the virtual key's budget.
        If budget is exceeded, Bifrost rejects with 429.
        \"\"\"
        try:
            raw = bifrost_governed.chat.completions.with_raw_response.create(
                model=f"openai/{OPENAI_MODEL}",
                messages=[{"role": "user", "content": prompt}]
            )
            response = raw.parse()
            headers = dict(raw.headers)
            return {
                "content":          response.choices[0].message.content,
                "budget_used":      headers.get("x-bifrost-budget-used"),
                "budget_remaining": headers.get("x-bifrost-budget-remaining")
            }
        except Exception as e:
            return {"error": str(e), "type": "budget_exceeded"}
else:
    print("BIFROST_VIRTUAL_KEY not set. Create one in the Bifrost Web UI to test budget governance.")"""))

    # 3.7 Prometheus Metrics
    cells.append(md("### 3.7 Feature 7 — Observability: Prometheus Metrics"))

    cells.append(code("""def bifrost_get_metrics():
    \"\"\"
    Bifrost exposes /metrics for Prometheus scraping.
    Also available in Web UI dashboard in real-time.
    \"\"\"
    try:
        response = httpx.get(f"{BIFROST_BASE_URL}/metrics")
        lines = response.text.split("\\n")
        metrics = {}
        for line in lines:
            if line.startswith("bifrost_"):
                parts = line.split(" ")
                if len(parts) >= 2:
                    metrics[parts[0]] = parts[1]
        return metrics
    except Exception as e:
        return {"error": str(e)}

metrics = bifrost_get_metrics()
print("Bifrost Metrics Sample:")
for k, v in list(metrics.items())[:10]:
    print(f"  {k}: {v}")"""))

    # 3.8 OpenTelemetry
    cells.append(md("### 3.8 Feature 8 — OpenTelemetry Tracing"))

    cells.append(code("""OTEL_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")

# No code changes needed - Bifrost handles this via env var at startup:
# BIFROST_OTEL_ENDPOINT=http://localhost:4317 npx -y @maximhq/bifrost

# Verify a trace exists by making a call and checking Jaeger/Grafana
raw = bifrost_openai.chat.completions.with_raw_response.create(
    model=f"openai/{OPENAI_MODEL}",
    messages=[{"role": "user", "content": "trace me"}],
    extra_headers={"x-bifrost-trace-id": "notebook-demo-001"}
)
response = raw.parse()
print(f"Trace ID injected: notebook-demo-001")
print(f"Check Jaeger at http://localhost:16686 for trace")
print(f"Response: {response.choices[0].message.content[:100]}...")"""))

    # 3.9 MCP Gateway
    cells.append(md("### 3.9 Feature 9 — MCP Gateway (Bifrost as MCP Client + Server)"))

    cells.append(code("""def bifrost_mcp_list_tools():
    \"\"\"List all MCP tools registered in Bifrost gateway.\"\"\"
    try:
        response = httpx.get(f"{BIFROST_BASE_URL}/mcp/tools")
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def bifrost_mcp_call_with_tools(prompt: str):
    \"\"\"
    Bifrost routes tool calls through the MCP gateway.
    Code Mode generates TypeScript declarations (saves up to 92% tokens at 500 tools).
    Agent Mode enables autonomous tool execution.
    \"\"\"
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "mcp": {
                    "enabled":   True,
                    "code_mode": True,
                    "servers":   ["filesystem", "web-search"]
                }
            }
        },
        timeout=60
    )
    return response.json()"""))

    # 3.10 Guardrails
    cells.append(md("### 3.10 Feature 10 — Guardrails (Content Safety)"))

    cells.append(code("""def bifrost_guardrail_demo(prompt: str):
    \"\"\"
    Bifrost Enterprise integrates with:
    - AWS Bedrock Guardrails
    - Azure Content Safety
    - Patronus AI
    Real-time blocking, compliant output enforcement.
    \"\"\"
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        headers={"Content-Type": "application/json"},
        json={
            "model":    f"openai/{OPENAI_MODEL}",
            "messages": [{"role": "user", "content": prompt}],
            "bifrost": {
                "guardrails": {
                    "enabled":    True,
                    "provider":   "aws_bedrock",
                    "on_violation": "block"
                }
            }
        },
        timeout=30
    )
    data = response.json()
    return {
        "content":          data.get("choices", [{}])[0].get("message", {}).get("content", str(data)),
        "guardrail_status": response.headers.get("x-bifrost-guardrail-status"),
        "violation_type":   response.headers.get("x-bifrost-guardrail-violation")
    }"""))

    # 3.11 Cluster Mode
    cells.append(md("### 3.11 Feature 11 — Adaptive Load Balancing (Cluster Mode)"))

    cells.append(code("""# Bifrost cluster mode - multiple Bifrost nodes behind a load balancer
# Configured via environment variable at startup:
# BIFROST_CLUSTER_NODES=node1:8080,node2:8080,node3:8080

def bifrost_cluster_info():
    \"\"\"Retrieve cluster node health from Bifrost.\"\"\"
    try:
        response = httpx.get(f"{BIFROST_BASE_URL}/cluster/health")
        return response.json()
    except Exception as e:
        return {"error": str(e), "note": "Cluster mode requires multiple Bifrost nodes"}"""))

    # 3.12 Secret Manager
    cells.append(md("""### 3.12 Feature 12 — Secret Manager Integration

Bifrost vault integration ensures API keys never appear in environment variables or code.
Supported: HashiCorp Vault, AWS Secrets Manager, GCP Secret Manager, Azure Key Vault.

Configuration at startup (no application code changes needed):

```
BIFROST_VAULT_ADDR=https://vault.company.com
BIFROST_VAULT_TOKEN=hvs.xxx
BIFROST_VAULT_PATH=secret/ai-gateway/keys
```

Keys are rotated automatically without restarting Bifrost. Virtual keys can be
invalidated centrally via the Web UI.

| Secret Manager          | Environment Variable        |
|------------------------|------------------------------|
| HashiCorp Vault        | BIFROST_VAULT_ADDR + BIFROST_VAULT_TOKEN |
| AWS Secrets Manager    | BIFROST_AWS_SECRET_NAME      |
| GCP Secret Manager     | BIFROST_GCP_SECRET_NAME      |
| Azure Key Vault         | BIFROST_AZURE_VAULT_NAME     |

**Result:** Zero API keys in environment variables or code. Automatic rotation without downtime.
"""))

    # ===========================================================================
    # SECTION 4: PORTKEY SETUP
    # ===========================================================================
    cells.append(md("""---
<a id="section-4"></a>
## Section 4: Portkey Setup & Architecture

> **Portkey** is a TypeScript-based, open-source AI gateway processing 2 trillion tokens/day.
> It offers failover, caching, virtual keys, guardrails, prompt management, and multimodal support
> via both cloud and self-hosted deployments.
>
> **Note:** This section uses **Portkey SDK v2.x**. The API patterns may differ from v1.x docs.
> We use the `with_raw_response` pattern to access response headers.
"""))

    cells.append(md("### 4.1 Installation & Client Setup"))

    cells.append(code("""from portkey_ai import Portkey, PORTKEY_GATEWAY_URL, createHeaders
from openai import OpenAI

portkey = Portkey(api_key=PORTKEY_API_KEY)

portkey_openai = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=PORTKEY_GATEWAY_URL,
    default_headers=createHeaders(
        provider="openai",
        api_key=PORTKEY_API_KEY
    )
)

portkey_self_hosted = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="http://localhost:8787/v1",
    default_headers=createHeaders(provider="openai")
)

print("Portkey clients initialized")"""))

    cells.append(md("### 4.2 Portkey Config Object (Core Concept)"))

    cells.append(code("""import json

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

print("Portkey config defined. This config drives fallback, load balancing, retry, and caching.")"""))

    # ===========================================================================
    # SECTION 5: PORTKEY FEATURE SHOWCASE
    # ===========================================================================
    cells.append(md("""---
<a id="section-5"></a>
## Section 5: Portkey Feature Showcase
"""))

    # 5.1 Basic Completion
    cells.append(md("### 5.1 Feature 1 — Basic Completion via Portkey"))

    cells.append(code("""def portkey_basic_call(prompt: str) -> dict:
    start = time.perf_counter()
    raw = portkey.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None
    )
    latency_ms = (time.perf_counter() - start) * 1000
    response = raw.parse()
    return {
        "content":        response.choices[0].message.content,
        "latency_ms":     round(latency_ms, 2),
        "tokens":         response.usage.total_tokens,
        "portkey_log_id": raw.headers.get("x-portkey-request-id")
    }"""))

    # 5.2 Fallback
    cells.append(md("### 5.2 Feature 2 — Fallback Routing via Config"))

    cells.append(code("""def portkey_fallback_demo(prompt: str):
    \"\"\"
    Portkey fallback using nested config strategy.
    Config is passed per-request or set as a saved config in dashboard.
    \"\"\"
    fallback_config = {
        "strategy": {"mode": "fallback"},
        "targets": [
            {
                "provider":        "openai",
                "api_key":         OPENAI_API_KEY,
                "override_params": {"model": "gpt-99-nonexistent"}
            },
            {
                "provider":        "anthropic",
                "api_key":         ANTHROPIC_API_KEY,
                "override_params": {"model": ANTHROPIC_MODEL, "max_tokens": 512}
            }
        ]
    }

    raw = portkey_openai.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        extra_headers={"x-portkey-config": json.dumps(fallback_config)}
    )
    response = raw.parse()
    return {
        "content":       response.choices[0].message.content,
        "provider_used": raw.headers.get("x-portkey-llm-api-provider")
    }"""))

    # 5.3 Load Balancing
    cells.append(md("### 5.3 Feature 3 — Load Balancing with Weights"))

    cells.append(code("""def portkey_load_balance_demo(prompt: str):
    lb_config = {
        "strategy": {"mode": "loadbalance"},
        "targets": [
            {
                "provider": "openai",
                "api_key":  OPENAI_API_KEY,
                "weight":   0.7,
                "override_params": {"model": OPENAI_MODEL}
            },
            {
                "provider": "anthropic",
                "api_key":  ANTHROPIC_API_KEY,
                "weight":   0.3,
                "override_params": {"model": ANTHROPIC_MODEL, "max_tokens": 512}
            }
        ]
    }

    results = []
    for i in range(5):
        raw = portkey_openai.chat.completions.with_raw_response.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            extra_headers={"x-portkey-config": json.dumps(lb_config)}
        )
        _ = raw.parse()
        provider = raw.headers.get("x-portkey-llm-api-provider")
        results.append(provider)
    return results"""))

    # 5.4 Semantic Caching
    cells.append(md("### 5.4 Feature 4 — Semantic Caching"))

    cells.append(code("""portkey_with_cache = Portkey(
    api_key=PORTKEY_API_KEY,
    cache={"mode": "semantic"}
)

def portkey_semantic_cache_demo():
    results = {}

    start = time.perf_counter()
    raw1 = portkey_with_cache.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate1"]}]
    )
    _ = raw1.parse()
    results["call_1_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_1_cache"]      = raw1.headers.get("x-portkey-cache-status")

    start = time.perf_counter()
    raw2 = portkey_with_cache.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": TEST_PROMPTS["duplicate2"]}]
    )
    _ = raw2.parse()
    results["call_2_latency_ms"] = round((time.perf_counter() - start) * 1000, 2)
    results["call_2_cache"]      = raw2.headers.get("x-portkey-cache-status")

    return results"""))

    # 5.5 Streaming
    cells.append(md("### 5.5 Feature 5 — Streaming (Multi-Provider Normalized)"))

    cells.append(code("""def portkey_stream(prompt: str):
    stream = portkey.chat.completions.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()"""))

    # 5.6 Retry
    cells.append(md("### 5.6 Feature 6 — Automatic Retry with Exponential Backoff"))

    cells.append(code("""portkey_with_retry = Portkey(
    api_key=PORTKEY_API_KEY,
    retry={"attempts": 5, "on_status_codes": [429, 500, 502]}
)

def portkey_retry_demo(prompt: str):
    raw = portkey_with_retry.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": prompt}]
    )
    response = raw.parse()
    return {
        "content":        response.choices[0].message.content,
        "retry_attempts": raw.headers.get("x-portkey-retry-attempt-count")
    }"""))

    # 5.7 Virtual Keys
    cells.append(md("### 5.7 Feature 7 — Virtual Keys (Scoped Access + Budget)"))

    cells.append(code("""# Virtual keys are created in the Portkey dashboard (app.portkey.ai)
# Each has: spending limits, rate limits, allowed models, expiry

if PORTKEY_TEAM_A_VIRTUAL_KEY and PORTKEY_TEAM_B_VIRTUAL_KEY:
    portkey_team_a = Portkey(api_key=PORTKEY_API_KEY, virtual_key=PORTKEY_TEAM_A_VIRTUAL_KEY)
    portkey_team_b = Portkey(api_key=PORTKEY_API_KEY, virtual_key=PORTKEY_TEAM_B_VIRTUAL_KEY)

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
else:
    print("PORTKEY_TEAM_A_VIRTUAL_KEY or PORTKEY_TEAM_B_VIRTUAL_KEY not set.")
    print("Create virtual keys in the Portkey dashboard to test multi-tenancy.")"""))

    # 5.8 Metadata & Tracing
    cells.append(md("### 5.8 Feature 8 — Metadata & Tracing"))

    cells.append(code("""portkey_with_meta = Portkey(
    api_key=PORTKEY_API_KEY,
    metadata={
        "_user":    "notebook-demo-user",
        "session":  "notebook-demo-001",
        "feature":  "rag-pipeline",
        "env":      "development"
    }
)

def portkey_metadata_demo(prompt: str):
    raw = portkey_with_meta.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": prompt}]
    )
    response = raw.parse()
    return {
        "content":  response.choices[0].message.content[:100],
        "log_id":   raw.headers.get("x-portkey-request-id"),
        "note":     "Find this request in Portkey dashboard by filtering metadata fields"
    }"""))

    # 5.9 Prompt Management
    cells.append(md("### 5.9 Feature 9 — Prompt Management (Portkey Prompt Registry)"))

    cells.append(code("""def portkey_prompt_registry_demo():
    \"\"\"
    Prompts stored in Portkey registry, fetched and rendered at request time.
    Variables can be injected at call time.
    NOTE: Requires a prompt_id created in the Portkey dashboard.
    \"\"\"
    try:
        response = portkey.prompts.completions.create(
            prompt_id="prompt_rag_system_v2",
            variables={
                "context":   "RAG retrieved documents content here...",
                "question":  "What are the key findings?",
                "user_name": "DemoUser"
            }
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Prompt registry requires a prompt_id created in Portkey dashboard: " + str(e)"""))

    # 5.10 Guardrails
    cells.append(md("### 5.10 Feature 10 — Guardrails (50+ Built-in)"))

    cells.append(code("""portkey_with_guardrails = Portkey(
    api_key=PORTKEY_API_KEY
)

def portkey_guardrail_demo(prompt: str):
    \"\"\"
    Portkey guardrails - 50+ pre-built checks:
    PII detection, toxicity, jailbreak detection, topic restriction, etc.
    Configured in Portkey dashboard -> Guardrails tab.
    \"\"\"
    raw = portkey_with_guardrails.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": prompt}],
        extra_headers={
            "x-portkey-guardrails": "pii-detection,toxicity-check"
        }
    )
    response = raw.parse()
    return {
        "content":          response.choices[0].message.content[:100],
        "guardrail_status": raw.headers.get("x-portkey-guardrail-result")
    }"""))

    # 5.11 MCP Gateway
    cells.append(md("### 5.11 Feature 11 — MCP Gateway (Portkey)"))

    cells.append(code("""def portkey_mcp_demo(prompt: str):
    \"\"\"
    Portkey MCP Gateway centralizes auth, access control, and observability
    for all MCP tool calls made by AI agents.
    \"\"\"
    raw = portkey.chat.completions.with_raw_response.create(
        model=OPENAI_MODEL,
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": prompt}],
        extra_headers={
            "x-portkey-mcp-servers": "filesystem,web-search,database"
        }
    )
    response = raw.parse()
    return response"""))

    # 5.12 Multimodal
    cells.append(md("### 5.12 Feature 12 — Multimodal (Vision + Audio + Image Gen)"))

    cells.append(code("""import base64

def portkey_vision_demo(image_path: str, question: str):
    \"\"\"Portkey supports vision across all providers via unified API.\"\"\"
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    response = portkey.chat.completions.create(
        model="gpt-4o",
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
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
    \"\"\"Text-to-speech via Portkey.\"\"\"
    response = portkey.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    return response

def portkey_image_gen_demo(prompt: str):
    \"\"\"Image generation via Portkey.\"\"\"
    response = portkey.images.generate(
        model="dall-e-3",
        prompt=prompt,
        n=1,
        size="1024x1024"
    )
    return response.data[0].url"""))

    # 5.13 Agent Framework Integration
    cells.append(md("### 5.13 Feature 13 — Agent Framework Integration (LangChain)"))

    cells.append(code("""from langchain_openai import ChatOpenAI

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
    return response.content"""))

    # ===========================================================================
    # SECTION 6: FEATURE COMPARISON
    # ===========================================================================
    cells.append(md("""---
<a id="section-6"></a>
## Section 6: Direct Feature-by-Feature Comparison
"""))

    cells.append(md("### 6.1 Comprehensive Feature Matrix"))

    cells.append(code("""import pandas as pd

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
    ],
    "Vanilla SDK": [
        "N/A", "1 per SDK", "No", "No", "No",
        "No", "No", "No", "No", "No",
        "Partial", "No", "No", "N/A", "N/A",
        "No", "No", "Python/Node", "N/A"
    ],
    "Bifrost": [
        "Yes (base_url change)",
        "20+ providers",
        "Yes - Auto",
        "Yes - Dual-layer (exact + vector)",
        "Yes - Weighted",
        "Yes - All providers -> OpenAI format",
        "Yes",
        "Yes (Code Mode, Agent Mode)",
        "Yes (Enterprise: AWS/Azure/Patronus)",
        "Yes - Prometheus + OTLP built-in",
        "No - Text only",
        "No",
        "Partial (LangChain)",
        "Yes - Self-hosted only",
        "No",
        "Yes - Vault/AWS/GCP/Azure",
        "Yes - Cluster mode",
        "Go",
        "Apache 2.0",
    ],
    "Portkey": [
        "Yes (base_url change)",
        "200+ providers",
        "Yes - Auto via config",
        "Yes - Simple + Semantic",
        "Yes - Weighted via config",
        "Yes - All providers -> OpenAI format",
        "Yes",
        "Yes (MCP Gateway)",
        "Yes - 50+ built-in guardrails",
        "Yes - Dashboard + Langfuse + Datadog",
        "Yes - Vision, Audio, Image Gen",
        "Yes - Prompt Registry + A/B",
        "Yes - LangChain, CrewAI, PydanticAI",
        "Yes - Self-hosted (npx/Docker)",
        "Yes - Portkey Cloud",
        "Partially (via cloud)",
        "Via cloud (managed)",
        "TypeScript",
        "MIT",
    ]
}

df = pd.DataFrame(feature_matrix)
df.set_index("Feature", inplace=True)
df"""))

    # ===========================================================================
    # SECTION 7: PERFORMANCE BENCHMARKS
    # ===========================================================================
    cells.append(md("""---
<a id="section-7"></a>
## Section 7: Performance Benchmarks

> **Methodology:** Measure end-to-end latency (including network overhead) for each provider.
> Each call uses the same simple prompt: "Reply with exactly one word: Hello"
"""))

    cells.append(md("### 7.1 Latency Overhead Measurement"))

    cells.append(code("""%%time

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

results = []

# Always benchmark vanilla OpenAI
results.append(benchmark_latencies(vanilla_openai_call, "Vanilla OpenAI SDK"))

# Benchmark Bifrost only if online
if bifrost_ok:
    results.append(benchmark_latencies(bifrost_basic_call, "Bifrost -> OpenAI"))

# Benchmark Portkey only if online
if portkey_ok:
    results.append(benchmark_latencies(portkey_basic_call, "Portkey -> OpenAI"))

benchmark_df = pd.DataFrame(results).set_index("label")
print(benchmark_df)"""))

    cells.append(md("### 7.2 Latency Visualization"))

    cells.append(code("""%%time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

def collect_latencies(call_fn, n=N_CALLS):
    lats = []
    for _ in range(n):
        start = time.perf_counter()
        call_fn(BENCHMARK_PROMPT)
        lats.append((time.perf_counter() - start) * 1000)
    return lats

raw_data = {}

raw_data["Vanilla OpenAI SDK"] = collect_latencies(vanilla_openai_call)

if bifrost_ok:
    raw_data["Bifrost -> OpenAI"] = collect_latencies(bifrost_basic_call)

if portkey_ok:
    raw_data["Portkey -> OpenAI"] = collect_latencies(portkey_basic_call)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("LLM Gateway Latency Comparison (ms)", fontsize=14)

plot_df = pd.DataFrame(raw_data)
plot_df.boxplot(ax=axes[0])
axes[0].set_title("Latency Distribution (Box Plot)")
axes[0].set_ylabel("Latency (ms)")
axes[0].tick_params(axis="x", rotation=20)

means = {k: statistics.mean(v) for k, v in raw_data.items()}
colors = ["#2196F3", "#FF9800", "#4CAF50"][:len(means)]
axes[1].bar(means.keys(), means.values(), color=colors)
axes[1].set_title("Mean End-to-End Latency (ms)")
axes[1].set_ylabel("Mean Latency (ms)")
axes[1].tick_params(axis="x", rotation=20)

plt.tight_layout()
plt.savefig("latency_comparison.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: latency_comparison.png")"""))

    # ===========================================================================
    # SECTION 8: COST ANALYSIS
    # ===========================================================================
    cells.append(md("""---
<a id="section-8"></a>
## Section 8: Cost Analysis & Semantic Caching Savings
"""))

    cells.append(code("""PRICING = {
    "gpt-4o-mini": {"input": 0.00015, "output": 0.00060},
    "gpt-4o":      {"input": 0.0025,  "output": 0.01000},
}

def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    p = PRICING.get(model, PRICING["gpt-4o-mini"])
    return (input_tokens / 1000 * p["input"]) + (output_tokens / 1000 * p["output"])

def cost_analysis_with_caching(
    n_requests: int = 1000,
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

cost_df = pd.DataFrame([
    cost_analysis_with_caching(1000,  0.30),
    cost_analysis_with_caching(10000, 0.40),
    cost_analysis_with_caching(50000, 0.50),
])
print(cost_df.to_string(index=False))"""))

    # ===========================================================================
    # SECTION 9: AGENTIC WORKFLOWS
    # ===========================================================================
    cells.append(md("""---
<a id="section-9"></a>
## Section 9: Agentic Workflows & MCP Gateway Comparison
"""))

    cells.append(md("### 9.1 ReACT Agent — Vanilla vs Gateway"))

    cells.append(code("""def vanilla_react_agent(user_query: str, tools: list):
    \"\"\"
    Vanilla OpenAI function calling - no gateway.
    Problems: no cost tracking, no failover if OpenAI is down,
    no audit log of tool calls, no token optimization.
    \"\"\"
    response = client_openai.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": user_query}],
        tools=tools,
        tool_choice="auto"
    )
    return response

def bifrost_react_agent(user_query: str):
    \"\"\"
    Bifrost MCP Gateway: tools auto-discovered from registered MCP servers.
    Code Mode reduces token usage 50-92% at scale.
    \"\"\"
    response = httpx.post(
        f"{BIFROST_BASE_URL}/v1/chat/completions",
        json={
            "model":    "openai/gpt-4o",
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

def portkey_react_agent(user_query: str):
    \"\"\"
    Portkey MCP Gateway: centralized auth, observability, PII redaction on tool outputs.
    \"\"\"
    raw = portkey.chat.completions.with_raw_response.create(
        model="gpt-4o",
        virtual_key=PORTKEY_OPENAI_VIRTUAL_KEY or None,
        messages=[{"role": "user", "content": user_query}],
        extra_headers={
            "x-portkey-mcp-servers": "filesystem,web-search,database",
            "x-portkey-guardrails":  "pii-detection"
        }
    )
    return raw.parse()"""))

    # ===========================================================================
    # SECTION 10: VERDICT
    # ===========================================================================
    cells.append(md("""---
<a id="section-10"></a>
## Section 10: Verdict & Decision Matrix
"""))

    cells.append(md("### 10.1 Summary Decision Table"))

    cells.append(code("""verdict_data = {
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
        "LiteLLM (100+ providers) - with caution post March 2026 incident",
        "Bifrost (11us overhead, Go architecture)",
        "Bifrost (self-hosted, Vault integration, cluster mode)",
        "Portkey (vision, audio, image gen - Bifrost is text-only)",
        "Both viable - Bifrost Code Mode saves 50-92% tokens",
        "Portkey (Prompt Registry + A/B testing - Bifrost lacks this)",
        "Both - Bifrost & Portkey both integrate with Claude Code",
        "Portkey (50+ guardrails, Langfuse + Datadog integration)",
    ],
    "Why": [
        "Overhead not worth it for <100 RPS",
        "Widest provider catalog - 100+ vs Bifrost 20 / Portkey 200",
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
print(verdict_df.to_string(index=False))"""))

    cells.append(md("### 10.2 Closing Visualization — Spider/Radar Chart"))

    cells.append(code("""import numpy as np
import matplotlib
matplotlib.use("Agg")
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
    vals_plot = vals + vals[:1]
    ax.plot(angles, vals_plot, "o-", linewidth=2, label=label, color=colors[label])
    ax.fill(angles, vals_plot, alpha=0.12, color=colors[label])

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, size=9)
ax.set_ylim(0, 10)
ax.set_title("LLM Gateway Feature Comparison\\n(Score out of 10)", size=13, pad=20)
ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))

plt.tight_layout()
plt.savefig("gateway_radar_chart.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved: gateway_radar_chart.png")"""))

    # ===========================================================================
    # FINAL: EXPORT CSV
    # ===========================================================================
    cells.append(md("""---
## Export Benchmark Results

The following cells export benchmark data and cost analysis to CSV for reproducibility.
"""))

    cells.append(code("""try:
    benchmark_df.to_csv("benchmark_results.csv")
    print("Saved: benchmark_results.csv")
except NameError:
    print("benchmark_df not available - run Section 7 first")

try:
    cost_df.to_csv("cost_analysis.csv", index=False)
    print("Saved: cost_analysis.csv")
except NameError:
    print("cost_df not available - run Section 8 first")"""))

    nb.cells = cells
    return nb


if __name__ == "__main__":
    nb = build_notebook()
    nbformat.write(nb, "llm_gateway_comparison.ipynb")
    print("Generated: llm_gateway_comparison.ipynb")