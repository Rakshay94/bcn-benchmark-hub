# BCN Benchmark Hub — Consulting Case Margin & Peer Engine

- **Project ID:** `P03` (Wave 1 — Data Analyst)
- **Mapped JDs:** JD-03 (Bain & Company BCN Data Analyst)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Global consulting case teams lose turnaround time normalizing multi-currency client financials and computing sector-level margin benchmarks.

## Architecture
FastAPI + SQLite Sector Window Benchmarking + Live Frankfurter ECB FX API + React/TypeScript/Zod UI

```mermaid
flowchart LR
  UI["TypeScript + React + Zod UI"] -->|"/api (X-Role RBAC)"| API["FastAPI Python Backend"]
  API -->|"Parameterized SQLite CTEs & Windows"| SQL["Domain Analytics Engine"]
  API -->|"Live Public API + Circuit Breaker"| EXT["External Telemetry / FX / DNS"]
```

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```
Or locally:
```bash
uvicorn backend.main:app --reload
cd frontend && npm install && npm run dev
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `10.71 ms` / `12.15 ms` |
| Upstream Fallback Recovery | `100.0%` |
| Static Checks | `ruff check` & `tsc --noEmit` passed (`0` errors) |

## Interview Case-Study Talking Points
Explain how live ECB FX normalization plus SQL sector window averages turn fragmented spreadsheets into reusable consulting benchmarking IP.
