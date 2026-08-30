#!/usr/bin/env python3
"""
Realtime Web Dashboard & API Server for OpenClaw Agent Factory.
Provides live metrics, active agent mesh visualizer, cluster detector, and routing test console.
"""

import os
import sys
import json
import time
from typing import Dict, Any

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

# Add scripts directory to path
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from telemetry import analyze_clusters, log_task
from synthesizer import generate_subagent
from evaluator import run_benchmark
from router import route_and_execute, list_active_agents
from lifecycle import audit_lifecycle
from semantic_cache import stats as cache_stats
from clustering_engine import discover_clusters

app = FastAPI(title="OpenClaw Agent Factory Dashboard", version="1.0.0")

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(STATIC_DIR, exist_ok=True)


class RouteRequest(BaseModel):
    prompt: str


class SeedRequest(BaseModel):
    domain: str = "financial_audit"
    count: int = 5


@app.get("/api/overview")
def get_overview() -> Dict[str, Any]:
    """Returns aggregated stats of the agent mesh."""
    agents = list_active_agents()
    clusters = analyze_clusters()
    c_stats = cache_stats()

    return {
        "active_subagents_count": len(agents),
        "discovered_clusters_count": len(clusters),
        "cached_entries": c_stats["total_cached_entries"],
        "tokens_saved": c_stats["tokens_saved"],
        "agents": agents,
        "clusters": clusters
    }


@app.post("/api/route")
def test_route(req: RouteRequest) -> Dict[str, Any]:
    """Tests routing an incoming query against the mesh."""
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    return route_and_execute(req.prompt)


@app.post("/api/trigger-cycle")
def trigger_full_cycle() -> Dict[str, Any]:
    """Triggers the full auto-specialization cycle."""
    clusters = analyze_clusters()
    if not clusters:
        # Seed and discover
        discover_clusters()
        clusters = analyze_clusters()

    eligible = [c for c in clusters if c["eligible"]]
    target = eligible[0] if eligible else (clusters[0] if clusters else None)

    if not target:
        return {"status": "no_cluster_found"}

    synth_res = generate_subagent(target["domain_tag"], target)
    bench_ok, bench_rep = run_benchmark(synth_res["agent_id"], synth_res["version"])

    return {
        "status": "cycle_completed",
        "synthesized": synth_res,
        "benchmark_passed": bench_ok,
        "benchmark_report": bench_rep
    }


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# Mount static assets
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
