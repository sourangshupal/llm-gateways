<p align="center">
  <h1 align="center">⚡ LLM Gateway Comparison</h1>
  <p align="center">
    <strong>Vanilla SDK vs Bifrost vs Portkey</strong><br>
    A production-grade, feature-by-feature comparison for AI engineers and platform teams.
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/python-3.12%2B-blue?logo=python&logoColor=white" alt="Python 3.12+" />
    <img src="https://img.shields.io/badge/openai-2.32-green?logo=openai&logoColor=white" alt="OpenAI SDK" />
    <img src="https://img.shields.io/badge/anthropic-0.97-orange?logo=anthropic&logoColor=white" alt="Anthropic SDK" />
    <img src="https://img.shields.io/badge/portkey-2.3-brightgreen?logoColor=white" alt="Portkey SDK" />
    <img src="https://img.shields.io/badge/license-MIT-informational" alt="License" />
  </p>
</p>

---

## 📖 Overview

Two focused, fully runnable Jupyter notebooks — one per gateway — demonstrating production-grade LLM gateway features side by side with vanilla SDK baselines.

| Notebook | Gateway | Description |
|----------|---------|-------------|
| `bifrost_gateway.ipynb` | 🟠 **Bifrost** | Go-based, open-source AI gateway by [Maxim AI](https://github.com/maximhq/bifrost) — self-hosted, Apache 2.0 |
| `portkey_gateway.ipynb` | 🟢 **Portkey** | TypeScript-based AI gateway by [Portkey AI](https://github.com/Portkey-AI/gateway) — cloud + self-hosted, MIT |

Both notebooks start with a **vanilla SDK baseline** (Section 1) before demonstrating gateway features.

---

## 🗺️ Notebook Maps

### `bifrost_gateway.ipynb`

```
Section 0  →  Environment Setup & Prerequisites
Section 1  →  Baseline: Vanilla OpenAI & Anthropic SDK
Section 2  →  Bifrost Setup & Architecture
Section 3  →  Bifrost Feature Showcase (12 Features)
  3.1   Drop-in SDK Replacement
  3.2   Automatic Failover / Provider Fallback
  3.3   Weighted Load Balancing
  3.4   Semantic Caching (Qdrant)
  3.5   Unified Streaming (OpenAI + Anthropic)
  3.6   Virtual Keys & Budget Governance
  3.7   Prometheus Metrics / Logs API
  3.8   OpenTelemetry Tracing (Jaeger)
  3.9   MCP Gateway (DeepWiki MCP via HTTP)
  3.10  Guardrails (AWS Bedrock / Azure / Patronus)
  3.11  Cluster Mode
  3.12  Secret Manager Integration
```

### `portkey_gateway.ipynb`

```
Section 0  →  Environment Setup & Prerequisites
Section 1  →  Baseline: Vanilla OpenAI & Anthropic SDK
Section 2  →  Portkey Setup & Architecture
Section 3  →  Portkey Feature Showcase (13 Features)
  3.1   Drop-in SDK Replacement
  3.2   Config-based Fallback
  3.3   Weighted Load Balancing
  3.4   Semantic Caching
  3.5   Unified Streaming
  3.6   Automatic Retry
  3.7   Virtual Keys & Budgets
  3.8   Metadata & Tracing
  3.9   Prompt Registry
  3.10  Guardrails (50+ checks)
  3.11  MCP Gateway
  3.12  Multimodal (Vision / TTS / Image)
  3.13  LangChain Integration
```

---

## ✨ Features Compared

### 🟠 Bifrost (12 Features)

| # | Feature | What It Demonstrates |
|---|---------|----------------------|
| 1 | **Drop-in SDK Replacement** | One-line `base_url` change from vanilla OpenAI/Anthropic |
| 2 | **Automatic Failover** | Fallback chain across providers with zero code |
| 3 | **Weighted Load Balancing** | Distribute traffic across API keys with weights |
| 4 | **Semantic Caching** | Dual-layer cache (exact hash + vector similarity via Qdrant) |
| 5 | **Unified Streaming** | Same client code for OpenAI and Anthropic streams |
| 6 | **Virtual Keys & Budgets** | Scoped API access with spending limits |
| 7 | **Prometheus Metrics** | Built-in logs API; full `/metrics` via plugin |
| 8 | **OpenTelemetry Tracing** | Zero-code OTLP export to Jaeger/Grafana |
| 9 | **MCP Gateway** | Code Mode (50-92% token savings) + Agent Mode |
| 10 | **Guardrails** | AWS Bedrock Guardrails, Azure Content Safety, Patronus AI |
| 11 | **Cluster Mode** | Multi-node deployment with health-aware routing |
| 12 | **Secret Manager** | HashiCorp Vault, AWS/GCP/Azure secret managers |

### 🟢 Portkey (13 Features)

| # | Feature | What It Demonstrates |
|---|---------|----------------------|
| 1 | **Drop-in SDK Replacement** | One-line config change from vanilla OpenAI |
| 2 | **Config-based Fallback** | Per-request JSON config for fallback chains |
| 3 | **Weighted Load Balancing** | Distribute 70/30 traffic across providers |
| 4 | **Semantic Caching** | Simple + semantic modes via cache header |
| 5 | **Unified Streaming** | Normalized SSE across all providers |
| 6 | **Automatic Retry** | Configurable retry with exponential backoff |
| 7 | **Virtual Keys** | Per-team scoped keys with budgets |
| 8 | **Metadata & Tracing** | Custom metadata per request |
| 9 | **Prompt Registry** | Version-controlled, A/B-testable prompts |
| 10 | **Guardrails (50+)** | PII, toxicity, jailbreak, topic restriction |
| 11 | **MCP Gateway** | Centralized auth and observability for MCP |
| 12 | **Multimodal** | Vision, TTS, image generation — unified API |
| 13 | **LangChain Integration** | Drop-in ChatOpenAI with full Portkey observability |

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **API Keys:** OpenAI, Anthropic (+ Portkey for `portkey_gateway.ipynb`)
- **Docker** (for Bifrost notebook)

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd llm-gateways
uv sync
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
PORTKEY_API_KEY=pk-...           # required for portkey_gateway.ipynb only

BIFROST_BASE_URL=http://localhost:8080
BIFROST_VIRTUAL_KEY=             # optional
PORTKEY_OPENAI_VIRTUAL_KEY=      # optional
```

### 3. Start Bifrost (required for `bifrost_gateway.ipynb`)

```bash
./start-bifrost.sh
```

This starts **Bifrost + Qdrant (semantic cache) + Jaeger (tracing)** via Docker on a shared network.

```
Bifrost UI  → http://localhost:8080
Jaeger UI   → http://localhost:16686
Qdrant REST → http://localhost:6333
```

Stop everything:

```bash
./start-bifrost.sh stop
```

### 4. Launch Notebooks

```bash
# Bifrost deep dive
uv run jupyter notebook bifrost_gateway.ipynb

# Portkey deep dive
uv run jupyter notebook portkey_gateway.ipynb
```

---

## ⚙️ Bifrost Configuration (`config.json`)

Bifrost is configured via `config.json` (mounted into the Docker container by `start-bifrost.sh`):

```json
{
  "providers": { ... },         // OpenAI + Anthropic keys (read from env vars)
  "mcp": {
    "client_configs": [
      {
        "name": "deepwiki",
        "connection_type": "http",
        "connection_string": "https://mcp.deepwiki.com/mcp",
        "tools_to_execute": ["*"]
      }
    ]
  },
  "vector_store": { ... },      // Qdrant for semantic cache
  "plugins": [ "otel", "semantic_cache" ]
}
```

MCP servers can also be added via the Bifrost Web UI at `http://localhost:8080`.

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | ≥2.0.0 | OpenAI SDK v2 (`with_raw_response` API) |
| `anthropic` | ≥0.90.0 | Anthropic SDK |
| `portkey-ai` | ≥2.0.0 | Portkey AI Gateway SDK |
| `httpx` | ≥0.28.0 | HTTP client for Bifrost REST calls |
| `pandas` | ≥3.0.0 | Feature comparison matrix |
| `matplotlib` | ≥3.10.0 | Charts |
| `python-dotenv` | ≥1.2.0 | `.env` file loading |
| `langchain-openai` | ≥1.2.0 | LangChain + Portkey integration demo |
| `numpy` | ≥2.0.0 | Radar chart computation |

---

## 📁 Project Structure

```
llm-gateways/
├── bifrost_gateway.ipynb     ← Bifrost deep dive notebook
├── portkey_gateway.ipynb     ← Portkey deep dive notebook
├── config.json               ← Bifrost config (providers, MCP, plugins)
├── start-bifrost.sh          ← One-command Docker setup (Bifrost + Qdrant + Jaeger)
├── BIFROST_SETUP.md          ← Bifrost prerequisites and feature status
├── .env.example              ← Environment variable template
├── .gitignore
└── README.md
```

---

## 🏆 Decision Matrix

| Scenario | Best Choice | Why |
|----------|------------|-----|
| Solo dev / prototyping (<100 RPS) | Vanilla SDK | Overhead not worth it |
| High-throughput, latency-critical (>500 RPS) | 🟠 **Bifrost** | 11µs overhead, Go goroutines |
| Enterprise self-hosted + VPC | 🟠 **Bifrost** | Apache 2.0, single binary, Vault integration |
| Multimodal pipelines (vision/audio/image) | 🟢 **Portkey** | Native multimodal across all modalities |
| Prompt A/B testing + version management | 🟢 **Portkey** | Prompt Registry + version control |
| Regulated industries (HIPAA, SOC2) | 🟢 **Portkey** | 50+ built-in guardrails |
| MCP governance for agentic workflows | Both | Bifrost Code Mode saves 50-92% tokens; Portkey has MCP Gateway |

---

## 🛡️ Security Notes

- **Never commit `.env`** — it contains API keys. `.env` is in `.gitignore`.
- **Virtual keys** (Bifrost and Portkey) provide scoped access with budget limits.
- `config.json` reads API keys from environment variables (`env.OPENAI_API_KEY`) — no hardcoded secrets.

---

## 🔗 Links & Resources

| Resource | URL |
|----------|-----|
| Bifrost Gateway | https://github.com/maximhq/bifrost |
| Portkey Gateway | https://github.com/Portkey-AI/gateway |
| Portkey Dashboard | https://app.portkey.ai/ |
| OpenAI Python SDK | https://github.com/openai/openai-python |
| Anthropic Python SDK | https://github.com/anthropics/anthropic-sdk-python |
| DeepWiki MCP Server | https://mcp.deepwiki.com/mcp |

---

## ⚖️ License

MIT License. Benchmark results and opinions represent findings at the time of writing (May 2026) and may change as the products evolve.

---

<p align="center">
  Built for the AI engineering community<br>
  <sub>If this helped you decide on a gateway, consider giving it a ⭐</sub>
</p>
