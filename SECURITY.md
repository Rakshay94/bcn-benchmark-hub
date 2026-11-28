# Security Policy — BCN Benchmark Hub

## Architecture Trust Boundaries
- **Isolated Cohort SQL:** All margin percentile and peer-benchmark CTEs run inside per-request `:memory:` SQLite instances.
- **Typed Client Contracts:** Frontend validates responses at runtime using Zod.

## RBAC & Secrets
- `/benchmark` enforces `X-Role` in `{case_analyst, manager, admin}` (`HTTP 403` otherwise).
- Zero hardcoded credentials; Frankfurter FX calls use public endpoints with fallback.

## Disclosure
Report issues to `rakshaysingh5@gmail.com` or GitHub Private Vulnerability Reporting on `Rakshay94/bcn-benchmark-hub`.
