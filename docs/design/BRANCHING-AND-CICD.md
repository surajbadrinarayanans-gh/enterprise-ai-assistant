# Branching, environments and CI/CD

| | |
|---|---|
| Status | Draft v0.1, 2026-12-20 |
| Owner | Platform lane (reviewed by developer lane) |

> **Why this document exists:** the branching model, the checks and the environments are one design. If they disagree, people bypass the process.

## 1. Branches
```
feature/*  ──PR──>  develop  ──PR──>  main
fix/*                (integration)     (always releasable, tagged vX.Y.Z)
```
| Branch | Purpose | Who may push | Merge style |
|---|---|---|---|
| `main` | Production-ready code | nobody directly; only PRs from `develop` (or `hotfix/*`) | merge commit (keeps release boundary) |
| `develop` | Integration of finished features; deploys automatically to the **dev** environment | nobody directly; only PRs | squash merge from feature branches |
| `feat/*`, `fix/*`, `docs/*`, `chore/*` | One logical change | the author | squash into `develop` |
| `hotfix/*` | Urgent production fix, branched from `main` | the author | PR to `main`, then back-merge to `develop` |
| `archive/v1` | Frozen old project | nobody | never merged |

## 2. Automated checks (required before merge)
| Stage | Runs on | Checks | Blocks merge? |
|---|---|---|---|
| **PR → develop** | every push to the PR | ruff check + format, type check, unit tests, integration tests (Postgres service container), build Docker image, Trivy image/dependency scan, gitleaks (secret scan), commit message lint, OpenAPI contract check | **yes** |
| **Merge to develop** | push to `develop` | everything above + push image to registry + deploy to **dev** + smoke test (`/healthz`, `/readyz`) | alerts on failure |
| **PR develop → main** | PR | full test suite, e2e tests, **eval quality gate** (golden set must not regress), load smoke test, IaC checks (`terraform fmt/validate`, tfsec/checkov), Helm lint | **yes** |
| **Merge to main** | push to `main` | tag release, promote the *same image* (no rebuild) to **prod**, manual approval (GitHub Environment), post-deploy smoke test, automatic rollback on failed health checks | approval required |

Principles: **build once, promote the same artifact** · fast checks first · no secrets in the repo (OIDC to AWS, no long-lived keys) · every deploy is reproducible from a git SHA.

## 3. Environments
| Env | Where | Deployed from | Data |
|---|---|---|---|
| **local** | Docker Compose (daily dev) and `kind` (Kubernetes practice) | your branch | fake/sample |
| **dev** | AWS, small and cheap, may be shut down off-hours | `develop`, automatic | sample |
| **prod** | AWS | `main`, after approval | real (later) |

## 4. Branch protection (turn on once the S0 CI exists)
Protect `main` and `develop`: require PR, require status checks, require CODEOWNERS review (one approval from the *other* person), dismiss stale approvals, linear history for `develop`, no force pushes, no deletions. Enable it only after the first CI workflow runs green, otherwise nothing can merge.

## 5. Production on AWS without a surprise bill
EKS charges about **$0.10/hour per cluster (~$73/month)** for the control plane (more if the Kubernetes version falls out of standard support), plus the worker nodes. For a learning project that is real money, so we separate *learning Kubernetes* from *running production cheaply*:

| Option | Control-plane fee | Fits when | Notes |
|---|---|---|---|
| **kind / k3d locally** | none | daily Kubernetes practice, Helm, Argo CD | free; this is where we learn K8s |
| **k3s on 1-2 small EC2 (Graviton) instances** | none | cheap always-on dev/prod with real Kubernetes manifests | we operate the cluster ourselves; great interview story; no HA |
| **ECS on EC2/Fargate** | none | simplest managed containers | different from K8s, but a valid, common AWS skill |
| **EKS, created and destroyed with Terraform** | ~$0.10/hr while it exists | short demo windows and practising EKS, IAM roles for service accounts, ALB ingress | `terraform destroy` after each session; set a budget alarm |
| **EKS 24/7** | ~$73/mo + nodes | only if funded | not the default |

**Recommendation:** run dev and prod on **k3s on EC2** (same Helm charts and Argo CD as everywhere), and use **EKS in short Terraform-managed windows** to learn and demo the managed path. Always: AWS Budgets alarm at a low threshold, tags on every resource, nightly shutdown for dev. Check current prices and any free-tier or credit offers on the AWS pricing pages before spending.
