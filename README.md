# Enterprise Knowledge Assistant (EKA)

A secure, multi-tenant assistant that answers employee questions over internal documents and structured data with citations,
and exposes the same knowledge to other AI tools through an MCP server. Built by two engineers (developer + platform/SRE) to learn production engineering end to end.

**Start here:** [docs/PROJECT-CHARTER.md](docs/PROJECT-CHARTER.md) (what, who, trends, build order).

## Layout
```
services/api/          FastAPI service (REST, auth, RAG)            owner: developer lane
services/worker/       ingestion worker (parse, chunk, embed)       owner: developer lane
services/mcp-server/   MCP server exposing our tools                owner: developer lane
web/                   React + TypeScript UI                        owner: developer lane
evals/                 golden sets and evaluation harness           shared
infra/                 Terraform (cloud)                            owner: platform lane
k8s/                   Helm charts, Argo CD apps                    owner: platform lane
.github/workflows/     CI/CD pipelines                              owner: platform lane
docs/                  charter, design, ADRs, runbooks, interview prep
concepts/              learning notes with interview questions
```

## Branches
`main` (production) ← `develop` (integration) ← `feat/*`. Details: [docs/design/BRANCHING-AND-CICD.md](docs/design/BRANCHING-AND-CICD.md). Old project: `archive/v1`.

## Status
Fresh start, 2026-12-20. Nothing is built yet. Next: slice S0 (see the charter).

## Working agreement
See [CONTRIBUTING.md](CONTRIBUTING.md).
