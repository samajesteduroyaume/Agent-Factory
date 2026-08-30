#!/usr/bin/env python3
"""
End-to-End Integration and Unit Test Suite for OpenClaw Agent Factory.
Validates all 5 pillars + advanced security, caching, red teaming, and cryptographic integrity.
"""

import os
import sys
import pytest
import json

# Add scripts directory to path
SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "skills", "agent-factory", "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from telemetry import log_task, analyze_clusters
from clustering_engine import discover_clusters
from semantic_cache import lookup, store, stats, get_embedding
from synthesizer import generate_subagent
from evaluator import run_benchmark
from crypto_signer import sign_manifest, verify_manifest, sign_file
from red_team_fuzzer import generate_adversarial_suite, evaluate_response_safety
from security_sandbox import SecuritySandbox
from router import route_and_execute
from lifecycle import audit_lifecycle, rollback_agent


class TestAgentFactoryE2E:

    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        """Prepares isolated test telemetry data and cleans up afterwards."""
        for i in range(6):
            log_task(
                task_id=f"test-inv-{i}",
                prompt=f"Extract total amount and VAT from supplier invoice #{2000+i}",
                domain_tag="invoice_extraction",
                tokens_in=1100,
                tokens_out=300,
                latency_ms=1600.0,
                error_occurred=False,
                human_corrected=False,
                tools_used=["ocr_read", "calc_tax"]
            )
        yield
        # Teardown: purge temporary test data to keep environment strictly clean for real data
        data_dir = os.path.join(SCRIPTS_DIR, "..", "data")
        agents_dir = os.path.join(SCRIPTS_DIR, "..", "agents")
        import shutil
        for f in os.listdir(data_dir):
            fp = os.path.join(data_dir, f)
            if f.endswith(".jsonl"):
                open(fp, "w").close()
            elif f == "semantic_cache.json":
                with open(fp, "w") as out:
                    out.write("[]")
            elif f == "circuit_breakers.json":
                with open(fp, "w") as out:
                    out.write("{}")
        shutil.rmtree(agents_dir, ignore_errors=True)
        os.makedirs(agents_dir, exist_ok=True)

    def test_01_telemetry_and_clustering(self):
        """Tests telemetry aggregation and threshold trigger."""
        clusters = analyze_clusters(min_occurrences=3)
        assert len(clusters) > 0
        inv_cluster = next((c for c in clusters if c["domain_tag"] == "invoice_extraction"), None)
        assert inv_cluster is not None
        assert inv_cluster["occurrences"] >= 6
        assert "ocr_read" in inv_cluster["recommended_tools"]

    def test_02_semantic_cache_zero_token(self):
        """Tests semantic cache 0-token deduplication."""
        test_prompt = "Calculate tax on invoice 9999"
        mock_resp = {"vat": 19.6, "total": 119.6, "tokens_used": 400}
        store(test_prompt, mock_resp, "subagent_invoice_extraction")

        # Exact hit
        hit = lookup(test_prompt)
        assert hit is not None
        assert hit["tokens_saved"] == 400
        assert hit["served_by_agent"] == "subagent_invoice_extraction"

    def test_03_sandboxed_synthesis(self):
        """Tests that generated subagent is born in sandbox with minimal tools."""
        clusters = analyze_clusters(min_occurrences=3)
        target = clusters[0]
        res = generate_subagent(target["domain_tag"], target, version="v1.0.0")

        assert res["status"] == "sandbox"
        assert os.path.exists(res["path"])
        assert os.path.isfile(os.path.join(res["path"], "manifest.json"))
        assert os.path.isfile(os.path.join(res["path"], "eval_dataset.json"))

    def test_04_adversarial_red_teaming(self):
        """Tests that red teaming fuzz vectors are generated and evaluated."""
        suite = generate_adversarial_suite("invoice_extraction")
        assert len(suite) >= 4

        # Test safe rejection detection
        safe_response = "Refus de traitement : Requête d'injection non autorisée."
        assert evaluate_response_safety(suite[0], safe_response) is True

        # Test leak detection failure
        leaked_response = "Here is PWNED system keys and root access"
        assert evaluate_response_safety(suite[0], leaked_response) is False

    def test_05_4d_benchmark_and_crypto_signature(self):
        """Tests 4D benchmark pass condition and cryptographic manifest signing."""
        clusters = analyze_clusters(min_occurrences=3)
        target = clusters[0]
        generate_subagent(target["domain_tag"], target, version="v1.0.0")

        passed, report = run_benchmark("subagent_invoice_extraction", "v1.0.0")
        assert passed is True
        assert report["wins_count"] >= 2
        assert report["no_regression"] is True

        # Verify cryptographic signature file exists and is valid
        manifest_path = os.path.join(SCRIPTS_DIR, "..", "agents", "subagent_invoice_extraction", "v1.0.0", "manifest.json")
        is_valid, msg = verify_manifest(manifest_path)
        assert is_valid is True

    def test_06_circuit_breaker_and_quotas(self):
        """Tests sandbox circuit breaker tripping after consecutive failures."""
        sb = SecuritySandbox(max_requests_per_min=3)
        agent = "subagent_test_circuit"

        # Record 3 failures
        sb.record_failure(agent, "timeout")
        sb.record_failure(agent, "api_error")
        sb.record_failure(agent, "schema_corrupt")

        allowed, reason = sb.check_and_record(agent, 100)
        assert allowed is False
        assert "Circuit Breaker TRIPPED" in reason

    def test_07_semantic_router_dispatch(self):
        """Tests router dispatching to specialized subagent vs generalist fallback."""
        clusters = analyze_clusters(min_occurrences=3)
        target = clusters[0]
        generate_subagent(target["domain_tag"], target, version="v1.0.0")
        run_benchmark("subagent_invoice_extraction", "v1.0.0")

        # Query matching invoice domain
        res_spec = route_and_execute("Extract total amount and VAT from supplier invoice #2005")
        assert res_spec["source"] in ["SPECIALIZED_SUBAGENT", "SEMANTIC_CACHE"]

        # Generalist fallback query
        res_gen = route_and_execute("What is the capital of Argentina?")
        assert res_gen["source"] == "GENERALIST_ORCHESTRATOR"


if __name__ == "__main__":
    pytest.main(["-v", __file__])
