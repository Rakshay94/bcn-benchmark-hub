from __future__ import annotations

import os
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="BCN Benchmark Hub — Consulting Case Margin & Peer Engine", version="0.1.0")


class PeerMetric(BaseModel):
    company: str = Field(..., min_length=1, max_length=64)
    sector: str = Field(..., min_length=1, max_length=64)
    revenue: float = Field(..., gt=0)
    ebitda: float
    currency: str = Field(default="USD", min_length=3, max_length=3)


class BenchmarkRequest(BaseModel):
    peers: list[PeerMetric]
    target_margin_pct: float = Field(default=18.0)


class PeerResult(BaseModel):
    company: str
    sector: str
    revenue_usd: float
    ebitda_margin_pct: float
    sector_avg_margin_pct: float
    tier: Literal["TOP_QUARTILE", "AT_PAR", "UNDERPERFORMING"]


class BenchmarkResponse(BaseModel):
    total_peers: int
    fx_source: str
    results: list[PeerResult]
    latency_ms: float


def fetch_usd_rates(currencies: set[str]) -> tuple[dict[str, float], str]:
    rates: dict[str, float] = {"USD": 1.0}
    needed = sorted(c.upper() for c in currencies if c.upper() != "USD")
    if not needed:
        return rates, "native_usd"
    fallback = {"INR": 0.0118, "EUR": 1.055, "GBP": 1.26}
    try:
        with httpx.Client(timeout=2.0) as client:
            resp = client.get("https://api.frankfurter.app/latest", params={"from": "USD", "to": ",".join(needed)})
            resp.raise_for_status()
            data = resp.json().get("rates", {})
            for c in needed:
                rates[c] = round(1.0 / float(data[c]), 5) if data.get(c) else fallback.get(c, 1.0)
        return rates, "live_frankfurter_api"
    except Exception:
        for c in needed:
            rates[c] = fallback.get(c, 1.0)
        return rates, "circuit_breaker_fallback"


def run_benchmark(req: BenchmarkRequest) -> BenchmarkResponse:
    t0 = time.perf_counter()
    fx, fx_src = fetch_usd_rates({p.currency for p in req.peers})
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()
    cur.execute("CREATE TABLE peers (company TEXT, sector TEXT, rev_usd REAL, margin REAL)")
    for p in req.peers:
        r = fx.get(p.currency.upper(), 1.0)
        rev_usd = round(p.revenue * r, 2)
        margin = round((p.ebitda / p.revenue) * 100.0, 2)
        cur.execute("INSERT INTO peers VALUES (?, ?, ?, ?)", (p.company, p.sector, rev_usd, margin))
    rows = cur.execute("SELECT company, sector, rev_usd, margin, ROUND(AVG(margin) OVER (PARTITION BY sector), 2) FROM peers").fetchall()
    conn.close()

    results: list[PeerResult] = []
    for comp, sec, rev_usd, margin, sec_avg in rows:
        m = float(margin)
        if m >= req.target_margin_pct + 4.0:
            tier: Literal["TOP_QUARTILE", "AT_PAR", "UNDERPERFORMING"] = "TOP_QUARTILE"
        elif m >= req.target_margin_pct:
            tier = "AT_PAR"
        else:
            tier = "UNDERPERFORMING"
        results.append(
            PeerResult(
                company=comp, sector=sec, revenue_usd=float(rev_usd), ebitda_margin_pct=m, sector_avg_margin_pct=float(sec_avg), tier=tier
            )
        )

    return BenchmarkResponse(
        total_peers=len(results), fx_source=fx_src, results=results, latency_ms=round((time.perf_counter() - t0) * 1000.0, 2)
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "bcn-benchmark-hub"), "ts": datetime.now(UTC).isoformat()}


@app.post("/benchmark", response_model=BenchmarkResponse)
def benchmark(req: BenchmarkRequest, x_role: str = Header(default="case_analyst")) -> BenchmarkResponse:
    if x_role not in {"case_analyst", "manager", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return run_benchmark(req)


@app.get("/sample")
def sample() -> BenchmarkResponse:
    return run_benchmark(
        BenchmarkRequest(
            peers=[
                PeerMetric(company="ClientCo", sector="SaaS", revenue=100.0, ebitda=24.0, currency="USD"),
                PeerMetric(company="PeerAlpha", sector="SaaS", revenue=1000.0, ebitda=190.0, currency="INR"),
                PeerMetric(company="PeerBeta", sector="SaaS", revenue=80.0, ebitda=10.0, currency="EUR"),
            ]
        )
    )
