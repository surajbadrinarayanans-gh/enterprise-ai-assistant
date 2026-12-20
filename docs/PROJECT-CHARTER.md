# Project Charter: Enterprise Knowledge Assistant (EKA) v2

| | |
|---|---|
| Status | Draft v0.1, 2026-12-20 |
| Authors | Claude (documents) · two engineers (code) |
| Replaces | v1 plan (single-person, DevOps-heavy). Old history is archived in the `main` branch until deleted. |

> **How to read this:** sections 1-3 say *what and who*, section 4 says *which trending technologies and why*,
> section 5 maps *developer concepts* to features, section 6 is the build order. Each section says why it exists.

## 1. Vision
**A proactive, local-first knowledge agent.** Today's assistants wait for a prompt. EKA also **watches** (new documents, support tickets,
policy changes, a daily schedule), **notices** what needs attention, and **prepares** the work, then **waits for a human approval** before any sensitive action.
This "proactive agent" idea is current in the market (for example [Anthropic's Claude Duet research preview](https://claude.com/duet)); we build our own, narrower, business-focused version and run most of its thinking on cheap local models.

**The business problem we solve: knowledge decay.** In support and operations teams, answers live in tickets and people's heads while the written docs go stale or contradict each other.
EKA proactively:
1. detects **repeated questions or tickets with no documented answer** and drafts a knowledge-base article for approval;
2. flags **stale or conflicting documents** when a newer policy appears;
3. sends a **daily briefing** (what changed, what needs a decision);
4. still answers on demand, with citations ("I don't know" when unsure).
Reactive Q&A (RAG) is the base; the proactive loop is the differentiator.

The same knowledge is exposed to other AI tools through an **MCP server**. A **model router** keeps easy, high-volume work on a small local model and escalates hard work to a cloud model
(see [local model feasibility](design/LOCAL-MODEL-FEASIBILITY.md)). The product is built to production standard (multi-tenant from day one) and is a **learning vehicle**: every feature must teach a skill that appears in current job descriptions.
Delivery model: [branching and CI/CD](design/BRANCHING-AND-CICD.md).

## 2. Two engineers, one balanced product
Goal: both people become stronger, well-rounded engineers. Each person **owns** an area and **reviews** the other's, so everyone learns both sides.

| | Developer lane (partner) | Platform/SRE lane (you) |
|---|---|---|
| Owns | API, business logic, data model, UI, agent, MCP server, tests | Docker, CI/CD, Terraform, Kubernetes, GitOps, observability, model serving, load/chaos tests |
| Reviews | Dockerfiles, CI changes, Helm values | API design, migrations, tests |
| Pairs on | Health/readiness endpoints, metrics, structured logs, config and secrets, SLOs, deployment of her services | same |

**Rules:** every feature has a *dev half* and a *platform half* (see section 6). Pull requests need one review from the other person.
No direct pushes to `main`.

## 3. Scope
Ingestion pipeline (docs → chunks → embeddings → Postgres + pgvector) · RAG API with citations and hybrid search ·
LangGraph agent (doc search + read-only SQL) · **MCP server** · LLM gateway (self-hosted small model + external API, failover, cost metering) ·
governance (PII redaction, audit log, guardrails) · **evaluation harness** · React + TypeScript UI · platform (Docker, kind, Terraform, cloud, GitHub Actions, Argo CD, OpenTelemetry, SLOs).

## 4. Trending topics we are adding (from market research, Dec 2026)
Sources are vendor and blog posts, so treat them as **directional signals**, not hard statistics.

| Topic | Why it matters now | Where it lives in EKA | Lane |
|---|---|---|---|
| **MCP (Model Context Protocol)** | Emerging standard for letting AI clients call your backend's tools and data; build the server once and any compatible client can use it | `services/mcp-server`: exposes `search_documents` and `query_database`; our agent also acts as an MCP *client* | Dev (+ auth/deploy by Platform) |
| **AI agents + orchestration** | Agents appear in about half of sampled AI-engineer postings | LangGraph agent with memory, tools, guardrails | Dev |
| **LLM evaluation** | Moving from demos to production needs measurable quality | `evals/`: golden set, faithfulness, regression gate in CI | Both |
| **OpenTelemetry for GenAI** | OTel is becoming the default; GenAI semantic conventions standardise LLM spans (tokens, model, latency); only a small share of firms have finished LLM observability | Trace every request → retrieval → LLM call; token/cost metrics; PII redaction in the collector | Platform (+ Dev instruments code) |
| **Inference as a platform concern** | KubeCon 2026 focused on GPU scheduling, inference networking, accelerator orchestration | Self-hosted model served on K8s (CPU locally, GPU path documented), autoscaling on queue depth | Platform |
| **Event-driven architecture** | Shift from request-response to async, event-driven backends | Upload → queue → ingestion worker; later Kafka/Redpanda | Both |
| **Python + FastAPI + typed APIs** | Python is the most requested specialised skill in AI-engineer postings | Everything in the backend | Dev |

Sources: [Lightcast](https://lightcast.io/blog/buildling-ai-takes-more-than-ai-skills) · [Simplilearn AI skills](https://www.simplilearn.com/ai-skills-that-became-valuable-article) ·
[Dev.to: AI engineer postings analysis](https://dev.to/gnana_6392e836fd500a957dc/ai-engineer-skills-companies-want-in-2026-3449-posting-analysis-5f9l) ·
[The New Stack: OTel 2026](https://thenewstack.io/can-opentelemetry-save-observability-in-2026/?p=22810950) ·
[Elastic: 2026 observability trends](https://www.elastic.co/blog/2026-observability-trends-generative-ai-opentelemetry) ·
[Grafana Labs: 2026 trends](https://grafana.com/blog/2026-observability-trends-predictions-from-grafana-labs-unified-intelligent-and-open) ·
[TechTarget: KubeCon EU 2026](https://www.techtarget.com/it-infrastructure/opinion/KubeCon-EU-2026-AI-tightens-the-dev-prod-loop) ·
[Nucamp: backend with Python, SQL, DevOps](https://www.nucamp.co/blog/the-complete-2026-guide-to-back-end-development-with-python-sql-and-devops-in-2026-building-for-the-)

## 5. Developer concept map (what the developer lane learns, and where)
| Concept | Feature that teaches it |
|---|---|
| REST design, versioning (`/v1`), pagination, problem-details errors (RFC 9457) | Documents and ask APIs |
| Validation and typing (Pydantic, type hints, mypy/pyright) | Request/response models |
| Async Python (`async/await`, concurrency, backpressure) | Ingestion, LLM calls, streaming |
| Relational modelling, indexes, transactions, migrations (SQLAlchemy 2 + Alembic) | `tenants`, `documents`, `chunks` |
| Authentication and authorization (API keys → JWT/OIDC, RBAC, tenant isolation) | Multi-tenant access |
| Background jobs, queues, retries, **idempotency**, dead-letter queues | Ingestion worker |
| Caching and rate limiting (Redis, token bucket) | Gateway and `/ask` |
| Streaming (SSE / WebSockets) | Token-by-token answers |
| Search: embeddings, chunking, hybrid search, reranking | Retrieval |
| Design patterns: ports and adapters (hexagonal), dependency injection, repository | LLM and embedding ports |
| Testing pyramid: unit, integration (Testcontainers), contract (OpenAPI), e2e, property-based | `tests/` per service |
| Frontend: React + TypeScript, state, API client generated from OpenAPI | `web/` |
| Security basics: OWASP top 10, prompt injection, secrets handling, SQL-injection-safe tool design | Agent SQL tool, guardrails |
| Observability from the code side: structured logs, metrics, traces | Instrumentation |
| Code quality: ruff, type checks, code review, Conventional Commits | Everyone |

## 6. Build order (vertical slices; each has a dev half and a platform half)
| Slice | Dev half | Platform half |
|---|---|---|
| S0 Skeleton | FastAPI app, `/healthz`, first test | uv, ruff, pre-commit, CI (lint + test) |
| S1 Data | Postgres models, Alembic, `POST /v1/documents` → 202 | Compose with pgvector, DB in CI, container image |
| S2 Ingestion | parse, chunk, embed, store; idempotent worker | queue, worker deployment, retries/DLQ metrics |
| S3 Ask | retrieval + prompt + citations + "I don't know" | tracing and latency SLI |
| S4 Evals | golden set and metrics | eval job in CI as a quality gate |
| S5 Tenancy | API keys, tenants, rate limit | secrets management, network policies |
| S6 UX | streaming answers, React UI | Dockerfile hardening, kind + Helm, Argo CD |
| S7 Agent | LangGraph + SQL tool + guardrails | read-only DB role, audit log |
| S8 MCP | MCP server (tools, auth) | deploy and expose MCP server, per-tool metrics |
| S8b Proactive loop | event triggers + scheduler, triage with a small model, drafts, **approval inbox**, audit trail | event bus/cron on K8s, retries, alerting on stuck approvals |
| S9 Gateway | provider ports, failover, PII redaction | self-hosted model serving, autoscaling, cost dashboards |
| S10 Hardening | load tests, chaos tests | SLOs, alerts, runbooks, cloud (Terraform) |

## 7. Open decisions (to settle in ADRs)
Monorepo vs separate repos (default: monorepo) · pgvector vs dedicated vector DB · Redpanda vs managed queue · embedding model (local vs API) · MCP transport and auth ·
GPU access (cloud spot instance for demos only) · production on AWS: k3s on EC2 vs ECS vs EKS windows (see branching and CI/CD doc) ·
local model choice and routing threshold (after benchmarks) · which proactive triggers ship first.
