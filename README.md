<p align="center">
  <h1 align="center">⚡ LLM Gateway Comparison</h1>
  <p align="center">
    <strong>Vanilla SDK vs Bifrost vs Portkey</strong><br>
    A production-grade, feature-by-feature comparison notebook for AI engineers and platform teams.
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/python-3.12%2B-blue?logo=python&logoColor=white" alt="Python 3.12+" />
    <img src="https://img.shields.io/badge/openai-2.32-green?logo=openai&logoColor=white" alt="OpenAI SDK" />
    <img src="https://img.shields.io/badge/anthropic-0.97-orange?logo=anthropic&logoColor=white" alt="Anthropic SDK" />
    <img src="https://img.shields.io/badge/portkey-2.3-brightgreen?logo=data:image/svg+xml;base64,&logoColor=white" alt="Portkey SDK" />
    <img src="https://img.shields.io/badge/license-MIT-informational" alt="License" />
  </p>
</p>

---

## 📖 Overview

This project provides a **fully runnable Jupyter Notebook** that performs a structured, feature-by-feature comparison of three approaches to working with LLMs:

| Approach | Description |
|----------|-------------|
| 🔵 **Vanilla SDK** | Raw OpenAI + Anthropic SDK calls — no gateway, no abstraction |
| 🟠 **Bifrost** | Go-based, open-source AI gateway by [Maxim AI](https://github.com/maximhq/bifrost) — self-hosted, Apache 2.0 |
| 🟢 **Portkey** | TypeScript-based, open-source AI gateway by [Portkey AI](https://github.com/Portkey-AI/gateway) — cloud + self-hosted, MIT |

**Target Audience:** AI Engineers, ML Platform Teams, Researchers, Educators

---

## 🗺️ Notebook Map

```
Section 0  →  🔧 Environment Setup & Prerequisites
Section 1  →  🔵 Baseline: Vanilla OpenAI & Anthropic SDK (No Gateway)
Section 2  →  🟠 Bifrost Setup & Architecture
Section 3  →  🟠 Bifrost Feature Showcase (12 Features)
Section 4  →  🟢 Portkey Setup & Architecture
Section 5  →  🟢 Portkey Feature Showcase (13 Features)
Section 6  →  📊 Direct Feature-by-Feature Comparison (Side-by-Side Matrix)
Section 7  →  ⚡ Performance Benchmarks (Latency Overhead Measurement)
Section 8  →  💰 Cost Analysis & Semantic Caching Savings
Section 9  →  🤖 Agentic Workflows & MCP Gateway Comparison
Section 10 →  🏆 Verdict & Decision Matrix (Radar Chart)
```

---

## ✨ Features Compared

### 🟠 Bifrost Features (12)

| # | Feature | What It Demonstrates |
|---|---------|----------------------|
| 1 | **Drop-in SDK Replacement** | One-line `base_url` change from vanilla OpenAI/Anthropic |
| 2 | **Automatic Failover** | Fallback chain across providers with zero code |
| 3 | **Weighted Load Balancing** | Distribute traffic across API keys with weights |
| 4 | **Semantic Caching** | Dual-layer cache (exact hash + vector similarity) |
| 5 | **Unified Streaming** | Same client code for OpenAI and Anthropic streams |
| 6 | **Virtual Keys & Budgets** | Scoped API access with spending limits |
| 7 | **Prometheus Metrics** | Built-in `/metrics` endpoint for monitoring |
| 8 | **OpenTelemetry Tracing** | Zero-code OTLP export to Jaeger/Grafana |
| 9 | **MCP Gateway** | Code Mode (50-92% token savings) + Agent Mode |
| 10 | **Guardrails** | AWS Bedrock Guardrails, Azure Content Safety, Patronus AI |
| 11 | **Cluster Mode** | Multi-node deployment with health-aware routing |
| 12 | **Secret Manager Integration** | HashiCorp Vault, AWS/GCP/Azure secret managers |

### 🟢 Portkey Features (13)

| # | Feature | What It Demonstrates |
|---|---------|----------------------|
| 1 | **Drop-in SDK Replacement** | One-line config change from vanilla OpenAI |
| 2 | **Config-based Fallback** | Per-request JSON config for provider fallback chains |
| 3 | **Weighted Load Balancing** | Distribute 70/30 traffic across providers |
| 4 | **Semantic Caching** | Simple + semantic cache modes via `x-portkey-cache-status` header |
| 5 | **Unified Streaming** | Normalized SSE across all providers |
| 6 | **Automatic Retry** | Configurable retry with exponential backoff |
| 7 | **Virtual Keys** | Per-team scoped keys with budgets (dashboard-managed) |
| 8 | **Metadata & Tracing** | Custom metadata per request for observability |
| 9 | **Prompt Registry** | Version-controlled, A/B-testable prompts via dashboard |
| 10 | **Guardrails (50+)** | PII detection, toxicity, jailbreak detection, topic restriction |
| 11 | **MCP Gateway** | Centralized auth and observability for MCP tool calls |
| 12 | **Multimodal** | Vision, TTS, and image generation through unified API |
| 13 | **LangChain Integration** | Drop-in ChatOpenAI with full Portkey observability |

### 🔵 Vanilla SDK — What's Missing

| Problem | Vanilla OpenAI | Vanilla Anthropic |
|---------|---------------|-------------------|
| Automatic failover | ❌ Manual | ❌ Manual |
| Multi-provider routing | ❌ Not possible | ❌ Not possible |
| Semantic caching | ❌ Not built-in | ❌ Not built-in |
| Unified cost tracking | ❌ Not built-in | ❌ Not built-in |
| Rate limit handling | ❌ Manual retry | ❌ Manual retry |
| Observability / tracing | ❌ External only | ❌ External only |
| Budget enforcement | ❌ Not possible | ❌ Not possible |
| MCP tool governance | ❌ Not possible | ❌ Not possible |
| Streaming normalization | ❌ Per-provider | ❌ Per-provider |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **API Keys:** OpenAI, Anthropic, Portkey
- **Bifrost** (optional, for Sections 2-3): `npx -y @maximhq/bifrost`

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd llm-gateways

# Install dependencies
uv sync
```

### 2. Configure Environment

```bash
# Copy the example env file and fill in your keys
cp .env.example .env
```

Edit `.env` with your actual API keys:

```env
# Required
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
PORTKEY_API_KEY=pk-...

# Optional
PORTKEY_OPENAI_VIRTUAL_KEY=
PORTKEY_TEAM_A_VIRTUAL_KEY=
PORTKEY_TEAM_B_VIRTUAL_KEY=
BIFROST_BASE_URL=http://localhost:8080
BIFROST_VIRTUAL_KEY=
```

> 💡 **Portkey API Key:** Sign up at [app.portkey.ai](https://app.portkey.ai/) to get your key.

### 3. Start Bifrost (Optional — Required for Sections 2-3)

```bash
# Option A: NPX (fastest, zero config)
npx -y @maximhq/bifrost

# Option B: Docker
docker run -p 8080:8080 -v $(pwd)/data:/app/data maximhq/bifrost
```

Then configure Bifrost in its Web UI at `http://localhost:8080`:
1. Go to **Providers** → add your OpenAI and Anthropic API keys
2. Go to **Virtual Keys** → create scoped keys with budgets (optional)

### 4. Launch the Notebook

```bash
uv run jupyter notebook llm_gateway_comparison.ipynb
```

---

## 📊 Benchmark Outputs

The notebook generates these output files:

| File | Description |
|------|-------------|
| `latency_comparison.png` | Box plot + bar chart of end-to-end latency per provider |
| `gateway_radar_chart.png` | Spider/radar chart comparing all 10 feature dimensions |
| `benchmark_results.csv` | Raw latency data (mean, p50, p95, p99) for reproducibility |
| `cost_analysis.csv` | Cache savings projections at 30%, 40%, 50% hit rates |

---

## 🧪 Notebook Architecture

```
llm_gateway_comparison.ipynb     ← The main notebook (101 cells)
├── Section 0:  Environment Setup
│   ├── Install dependencies (%%capture)
│   ├── Load .env + SDK version verification
│   ├── Gateway health checks (Bifrost + Portkey)
│   └── Shared test prompts & model config
├── Section 1:  Vanilla SDK Baseline
│   ├── OpenAI chat completion (with_raw_response pattern)
│   ├── Anthropic chat completion
│   ├── OpenAI streaming
│   └── Manual fallback demo
├── Section 2:  Bifrost Setup
│   ├── NPX/Docker deployment
│   ├── Web UI configuration
│   └── Drop-in client initialization
├── Section 3:  Bifrost Features (12 demos)
├── Section 4:  Portkey Setup
│   ├── SDK + OpenAI drop-in initialization
│   └── Config object explanation
├── Section 5:  Portkey Features (13 demos)
├── Section 6:  Feature Matrix (pandas DataFrame)
├── Section 7:  Latency Benchmarks (20 calls × 3 providers)
├── Section 8:  Cost Analysis (cache savings calculator)
├── Section 9:  Agent/MCP comparison (Vanilla vs Bifrost vs Portkey)
└── Section 10: Verdict + Radar Chart + CSV Export
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | ≥2.0.0 | OpenAI SDK (v2 with `with_raw_response` API) |
| `anthropic` | ≥0.90.0 | Anthropic SDK |
| `portkey-ai` | ≥2.0.0 | Portkey AI Gateway SDK |
| `httpx` | ≥0.28.0 | HTTP client for Bifrost REST calls |
| `pandas` | ≥3.0.0 | Feature comparison matrix + benchmark tables |
| `matplotlib` | ≥3.10.0 | Latency box plots + radar chart |
| `seaborn` | ≥0.13.2 | Statistical visualizations |
| `rich` | ≥13.7.1 | Terminal pretty-printing |
| `python-dotenv` | ≥1.2.0 | `.env` file loading |
| `jupyter` | ≥1.1.0 | Notebook runtime |
| `ipywidgets` | ≥8.1.5 | Interactive notebook widgets |
| `tqdm` | ≥4.67.0 | Progress bars for benchmarks |
| `langchain-openai` | ≥1.2.0 | LangChain + Portkey integration demo |
| `numpy` | ≥2.0.0 | Radar chart computation |

---

## 🔄 Key API Migrations from Original Plan

This notebook has been updated from the original plan to use the **latest SDK versions** (April 2026):

| Original (Plan) | Updated (Notebook) | Why |
|-----------------|---------------------|-----|
| `openai==1.75.0` | `openai>=2.0.0` | v2 has breaking changes; `with_raw_response` replaces `_raw_response` |
| `anthropic==0.49.0` | `anthropic>=0.90.0` | Latest stable with current API |
| `portkey-ai==1.12.0` | `portkey-ai>=2.0.0` | v2 has new constructor patterns |
| `pandas==2.2.2` | `pandas>=3.0.0` | v3 requires Python ≥3.11 |
| `rich==13.7.1` | `rich>=13.7.1` | Pinned to accommodate workspace constraints |
| `FALLBACK_MODEL = "gpt-3.5-turbo"` | `FALLBACK_MODEL = "gpt-4o-mini"` | `gpt-3.5-turbo` deprecated |

### OpenAI SDK v2: `with_raw_response` Pattern

The biggest code change is how response headers are accessed:

```python
# ❌ OLD (openai <2.0 — what the original plan used):
response = client.chat.completions.create(...)
headers = dict(response._raw_response.headers)

# ✅ NEW (openai >=2.0 — what this notebook uses):
raw = client.chat.completions.with_raw_response.create(...)
parsed = raw.parse()
headers = dict(raw.headers)
content = parsed.choices[0].message.content
```

This pattern is used consistently throughout the notebook wherever gateway-specific response headers need to be inspected (Bifrost headers like `x-bifrost-cache-status`, Portkey headers like `x-portkey-request-id`).

---

## 🏆 Decision Matrix (Quick Reference)

| Scenario | Best Choice | Why |
|----------|------------|-----|
| Solo dev / prototyping (<100 RPS) | Vanilla SDK | Overhead not worth it |
| High-throughput, latency-critical (>500 RPS) | 🟠 **Bifrost** | 11µs overhead, Go goroutines beat Python GIL |
| Enterprise self-hosted + VPC | 🟠 **Bifrost** | Apache 2.0, single binary, Vault integration |
| Multimodal pipelines (vision/audio/image) | 🟢 **Portkey** | Only gateway with native multimodal across all modalities |
| Prompt A/B testing + version management | 🟢 **Portkey** | Prompt Registry + version control |
| Regulated industries (HIPAA, SOC2) | 🟢 **Portkey** | 50+ built-in guardrails, Langfuse + Datadog |
| MCP governance for agentic workflows | Both | Bifrost Code Mode saves 50-92% tokens; Portkey has MCP Gateway |

---

## 🛡️ Security Notes

- **Never commit `.env`** — it contains API keys. `.env` is in `.gitignore`.
- **Virtual keys** (Bifrost and Portkey) provide scoped access with budget limits — use them instead of raw API keys in production.
- **Bifrost Vault integration** ensures API keys never appear in environment variables or code.
- The notebook uses `with_raw_response` which does **not** log sensitive headers.

---

## 📁 Project Structure

```
llm-gateways/
├── llm_gateway_comparison.ipynb   ← Main notebook (101 cells)
├── llm_gateway_comparison_notebook_plan.md   ← Original implementation plan
├── build_notebook.py              ← Notebook generation script (for reproducibility)
├── pyproject.toml                 ← uv dependency config
├── .env.example                   ← Template for environment variables
├── .gitignore
└── README.md                       ← You are here
```

### Generated Outputs (created by running the notebook)

```
llm-gateways/
├── latency_comparison.png          ← Box plot + bar chart
├── gateway_radar_chart.png        ← Spider/radar chart
├── benchmark_results.csv           ← Raw latency data
└── cost_analysis.csv               ← Cache savings projections
```

---

## 🧩 Rebuilding the Notebook

If you want to regenerate the notebook from the Python script (e.g., after making structural changes):

```bash
uv run python3 build_notebook.py
```

This will overwrite `llm_gateway_comparison.ipynb` with a fresh copy. The script uses `nbformat` to produce valid Jupyter notebook JSON.

---

## 🔗 Links & Resources

| Resource | URL |
|----------|-----|
| OpenAI Python SDK | https://github.com/openai/openai-python |
| Anthropic Python SDK | https://github.com/anthropics/anthropic-sdk-python |
| Bifrost Gateway | https://github.com/maximhq/bifrost |
| Portkey Gateway | https://github.com/Portkey-AI/gateway |
| Portkey Dashboard | https://app.portkey.ai/ |
| Portkey Python SDK | https://github.com/Portkey-AI/portkey-python-sdk |
| OpenAI API Docs | https://platform.openai.com/docs |
| Anthropic API Docs | https://docs.anthropic.com |

---

## ⚖️ License

This project is licensed under the **MIT License**. The comparison data, benchmark results, and opinions represent findings at the time of writing (April 2026) and may change as the products evolve.

---

<p align="center">
  Built with ❤️ for the AI engineering community<br>
  <sub>If this helped you decide on a gateway, consider giving it a ⭐!</sub>
</p>