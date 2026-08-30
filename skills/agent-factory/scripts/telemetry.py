#!/usr/bin/env python3
"""
Telemetry Engine for OpenClaw Agent Factory.
Logs tasks, tracks token cost, latency, errors, and identifies specialization candidates.
"""

import json
import os
import time
import math
from typing import List, Dict, Any, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
LOGS_FILE = os.path.join(DATA_DIR, "task_telemetry.jsonl")


def init_storage():
    os.makedirs(DATA_DIR, exist_ok=True)


def log_task(
    task_id: str,
    prompt: str,
    domain_tag: str,
    tokens_in: int,
    tokens_out: int,
    latency_ms: float,
    error_occurred: bool,
    human_corrected: bool,
    tools_used: List[str],
    synthetic_embedding: Optional[List[float]] = None
):
    """Logs an executed task with performance metrics."""
    init_storage()
    entry = {
        "timestamp": time.time(),
        "task_id": task_id,
        "prompt": prompt,
        "domain_tag": domain_tag,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "total_tokens": tokens_in + tokens_out,
        "latency_ms": latency_ms,
        "error_occurred": error_occurred,
        "human_corrected": human_corrected,
        "tools_used": tools_used,
        "synthetic_embedding": synthetic_embedding or [0.1] * 8
    }
    with open(LOGS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def analyze_clusters(
    min_occurrences: int = 5,
    cost_weight: float = 0.4,
    latency_weight: float = 0.3,
    error_weight: float = 0.3,
    threshold: float = 50.0
) -> List[Dict[str, Any]]:
    """
    Analyzes telemetry logs, groups by domain tag/cluster,
    and returns clusters meeting the specialization score threshold.
    """
    if not os.path.exists(LOGS_FILE):
        return []

    clusters: Dict[str, List[Dict[str, Any]]] = {}
    with open(LOGS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                tag = item.get("domain_tag", "general")
                clusters.setdefault(tag, []).append(item)

    candidates = []
    for tag, tasks in clusters.items():
        count = len(tasks)
        if count < min_occurrences:
            continue

        avg_tokens = sum(t["total_tokens"] for t in tasks) / count
        avg_latency = sum(t["latency_ms"] for t in tasks) / count
        error_rate = sum(1 for t in tasks if t["error_occurred"] or t["human_corrected"]) / count

        # Normalized score
        token_cost_score = min(avg_tokens / 100.0, 100.0)
        latency_score = min(avg_latency / 50.0, 100.0)
        error_score = error_rate * 100.0

        composite_score = count * (
            cost_weight * token_cost_score +
            latency_weight * latency_score +
            error_weight * error_score
        )

        all_tools = set()
        for t in tasks:
            all_tools.update(t.get("tools_used", []))

        candidates.append({
            "domain_tag": tag,
            "occurrences": count,
            "avg_tokens": round(avg_tokens, 1),
            "avg_latency_ms": round(avg_latency, 1),
            "error_rate": round(error_rate, 2),
            "composite_score": round(composite_score, 2),
            "eligible": composite_score >= threshold,
            "recommended_tools": list(all_tools),
            "recent_tasks": tasks[-min_occurrences:]
        })

    return sorted(candidates, key=lambda x: x["composite_score"], reverse=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Telemetry Engine")
    parser.add_argument("--analyze", action="store_true", help="Analyze clusters for specialization")
    parser.add_argument("--seed-mock", action="store_true", help="Seed mock telemetry logs")
    args = parser.parse_args()

    init_storage()

    if args.seed_mock:
        # Seed mock recurring tasks (e.g. invoice extraction & git log parsing)
        for i in range(8):
            log_task(
                task_id=f"inv-{i+1}",
                prompt=f"Extract total amount and VAT from supplier invoice #{1000+i}",
                domain_tag="invoice_extraction",
                tokens_in=1200,
                tokens_out=350,
                latency_ms=1800.0 + (i * 50),
                error_occurred=(i == 2),
                human_corrected=(i == 3),
                tools_used=["ocr_read", "calc_tax"]
            )
        for i in range(6):
            log_task(
                task_id=f"git-{i+1}",
                prompt=f"Summarize git commit changelog for release v1.{i}",
                domain_tag="git_changelog",
                tokens_in=2500,
                tokens_out=600,
                latency_ms=2400.0,
                error_occurred=False,
                human_corrected=False,
                tools_used=["run_command"]
            )
        print("✅ Mock telemetry seeded.")

    if args.analyze or not args.seed_mock:
        results = analyze_clusters()
        print("\n📊 --- Rapport de Télémétrie des Clusters ---")
        for res in results:
            status = "🚨 ÉLIGIBLE À LA CRÉATION" if res["eligible"] else "⏳ En observation"
            print(f"- Domaine: {res['domain_tag']} | Occurrences: {res['occurrences']} | Score: {res['composite_score']} -> {status}")
            print(f"  Outils recommandés: {res['recommended_tools']} | Erreurs: {res['error_rate']*100}% | Latence moy: {res['avg_latency_ms']}ms")
