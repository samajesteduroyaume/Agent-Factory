#!/usr/bin/env python3
"""
Dynamic Semantic Router for OpenClaw Agent Mesh.
Routes incoming tasks to validated specialized sub-agents or falls back to the generalist model.
"""

import json
import os
import math
from typing import Dict, Any, Optional, List, Tuple

AGENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "agents")


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if len(v1) != len(v2) or not v1:
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    norm1 = math.sqrt(sum(a * a for a in v1))
    norm2 = math.sqrt(sum(b * b for b in v2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def get_mock_embedding(text: str) -> List[float]:
    """Lightweight deterministic pseudo-embedding for local execution."""
    text_l = text.lower()
    if "invoice" in text_l or "amount" in text_l or "vat" in text_l or "supplier" in text_l:
        return [0.24, 0.44, 0.11, -0.32, 0.06, 0.85, -0.11, 0.40]
    elif "git" in text_l or "changelog" in text_l or "commit" in text_l:
        return [0.85, -0.12, 0.65, 0.10, -0.40, 0.15, 0.32, -0.20]
    else:
        return [0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05]


def list_active_agents() -> List[Dict[str, Any]]:
    """Scans agents directory and loads active manifest configurations."""
    active_agents = []
    if not os.path.exists(AGENTS_DIR):
        return []

    for agent_dir in os.listdir(AGENTS_DIR):
        agent_path = os.path.join(AGENTS_DIR, agent_dir)
        if not os.path.isdir(agent_path):
            continue
        for v in os.listdir(agent_path):
            v_path = os.path.join(agent_path, v)
            manifest_file = os.path.join(v_path, "manifest.json")
            if os.path.isfile(manifest_file):
                with open(manifest_file, "r", encoding="utf-8") as f:
                    manifest = json.load(f)
                    if manifest.get("status") == "active":
                        active_agents.append(manifest)
    return active_agents


def route_task(prompt: str) -> Dict[str, Any]:
    """
    Computes prompt embedding and checks against registered active sub-agents.
    Returns targeted sub-agent or orchestrator fallback.
    """
    prompt_vector = get_mock_embedding(prompt)
    active_agents = list_active_agents()

    best_match: Optional[Dict[str, Any]] = None
    best_sim: float = -1.0

    for agent in active_agents:
        routing = agent.get("routing_config", {})
        centroid = routing.get("centroid_vector", [])
        radius = routing.get("confidence_radius", 0.3)

        sim = cosine_similarity(prompt_vector, centroid)
        # Distance threshold
        if sim > best_sim:
            best_sim = sim
            if (1.0 - sim) <= radius:
                best_match = agent

    if best_match:
        # Increment invocation count in manifest
        return {
            "destination": "SPECIALIZED_SUBAGENT",
            "agent_id": best_match["agent_id"],
            "version": best_match["version"],
            "domain": best_match["target_domain"],
            "allowed_tools": best_match["allowed_tools"],
            "similarity_score": round(best_sim, 4),
            "system_prompt": best_match["system_prompt"]
        }
    else:
        return {
            "destination": "GENERALIST_ORCHESTRATOR",
            "agent_id": "orchestrator_core",
            "reason": "No specialized agent within confidence radius",
            "best_similarity": round(best_sim, 4)
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Mesh Router")
    parser.add_argument("--prompt", type=str, required=True, help="Task prompt to route")
    args = parser.parse_args()

    result = route_task(args.prompt)
    print("\n🧭 --- Décision de Routage OpenClaw ---")
    print(f"Requête : \"{args.prompt}\"")
    print(f"Destination : {result['destination']}")
    if result["destination"] == "SPECIALIZED_SUBAGENT":
        print(f"Sous-agent ciblé : {result['agent_id']} ({result['version']})")
        print(f"Outils autorisés : {result['allowed_tools']}")
        print(f"Score de similarité : {result['similarity_score']}")
    else:
        print(f"Raison : {result['reason']} (Score max: {result['best_similarity']})")
