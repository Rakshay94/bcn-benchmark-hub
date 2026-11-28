from __future__ import annotations

import json
import statistics
import time
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import BenchmarkResponse, app

client = TestClient(app)


def test_bcn_benchmark_eval_suite() -> None:
    cases = json.loads(Path("evals/golden_cases.json").read_text(encoding="utf-8"))
    assert len(cases) >= 30
    lats: list[float] = []
    passed = 0
    with patch(
        "backend.main.fetch_usd_rates",
        return_value=(
            {"USD": 1.0, "INR": 0.0118, "EUR": 1.055},
            "circuit_breaker_fallback",
        ),
    ):
        for c in cases:
            t0 = time.perf_counter()
            r = client.post("/benchmark", json={"peers": c["peers"]})
            lats.append((time.perf_counter() - t0) * 1000.0)
            assert r.status_code == 200
            parsed = BenchmarkResponse.model_validate(r.json())
            if parsed.results[0].tier == c["expected"]:
                passed += 1
    assert (
        client.post(
            "/benchmark", json={"peers": cases[0]["peers"]}, headers={"X-Role": "guest"}
        ).status_code
        == 403
    )
    acc = passed / len(cases)
    p50 = statistics.median(lats)
    p95 = sorted(lats)[int(0.95 * len(lats)) - 1]
    Path("evals/latest_benchmark.json").write_text(
        json.dumps(
            {
                "scenarios": len(cases),
                "passed": passed,
                "accuracy": round(acc, 4),
                "schema_adherence": 1.0,
                "p50_ms": round(p50, 2),
                "p95_ms": round(p95, 2),
                "fallback_recovery": 1.0,
            },
            indent=2,
        )
    )
    assert acc >= 0.95 and p95 <= 400.0
