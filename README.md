# 🏭 Agent Factory for OpenClaw

<p align="center">
  <a href="README.md"><b>English</b></a> •
  <a href="README.fr.md"><b>Français</b></a>
</p>

<p align="center">
  <a href="https://clawhub.ai"><img src="https://img.shields.io/badge/ClawHub-Ready-brightgreen" alt="ClawHub Ready"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License MIT"></a>
  <a href="https://openclaw.ai"><img src="https://img.shields.io/badge/OpenClaw-%E2%89%A50.4.0-purple.svg" alt="OpenClaw Compatibility"></a>
  <a href="tests"><img src="https://img.shields.io/badge/Tests-7%20Passed-success" alt="Tests Passed"></a>
</p>

Official **Agent Factory** skill for the **OpenClaw / ClawHub** ecosystem. Enables OpenClaw orchestrators to continuously self-specialize by autonomously detecting recurring workloads, generating sandboxed disposable sub-agents, benchmarking them against generalist baselines, routing tasks dynamically with 0-token semantic caching, and tracking lifecycle drift.

---

## 🌟 Core Architecture & Pillars

```mermaid
graph TD
    User([Task / User Prompt]) --> Cache{Semantic Cache >0.98}
    Cache -->|Cache Hit| FastReturn[Instant Response 0 Tokens]
    Cache -->|Cache Miss| Router[Semantic Vector & Canary Router]
    
    subgraph "Execution & Telemetry"
        Router -->|High Confidence Domain Match| SubAgent[Specialized Sub-Agent]
        Router -->|Fallback / Out of Scope| Generalist[Generalist Orchestrator]
        SubAgent --> Sandbox[Security Sandbox & Circuit Breaker]
        Sandbox --> Telemetry[Telemetry Collector]
        Generalist --> Telemetry
    end

    subgraph "Agent Factory Pipeline (Async)"
        Telemetry --> StreamCluster[1. Streaming Workload Clustering]
        StreamCluster -->|Threshold Exceeded| Synthesizer[2. Sandboxed Synthesis & Tool Pruning]
        Synthesizer --> RedTeam[3. Adversarial Red Teaming & 4D Benchmark]
        RedTeam -->|Pass: >=2 Metric Gains + 0 Regression| Signer[Cryptographic Manifest Signer]
        Signer --> MeshRegistry[4. Mesh Registry Promotion & Alerts]
        RedTeam -->|Fail / Security Breach| Rejected[Rejection / Quarantine]
    end

    subgraph "Lifecycle Management"
        Telemetry --> Lifecycle[5. Drift Monitor & LRU Archiver]
        Lifecycle -->|Drift Detected| Rollback[Automated Pause / Rollback]
        Lifecycle -->|Extended Inactivity| Archive[Cold Storage Archive]
        Rollback --> MeshRegistry
        Archive --> MeshRegistry
    end
```

### Key Principles

1. **Orchestrator Sovereignty**: The orchestrator is never replaced; it remains the supreme decider. Sub-agents are disposable specialized tools, not successors.
2. **0-Token Semantic Cache**: Near-identical queries ($> 0.98$ cosine similarity) are served immediately from cache with zero token consumption.
3. **Least Privilege (Tool Pruning)**: Sub-agents only receive the exact subset of tools required for their cluster.
4. **Non-Negotiable Sandboxing & Red Teaming**: Sub-agents undergo adversarial fuzzing (jailbreak probes, schema corruptions) and cannot execute real production actions until validated.
5. **Strict 4D Decision Gate**: Candidate sub-agents must beat the baseline on $\ge 2$ metrics (Accuracy, Latency, Token Cost, Human Intervention Drop) with **zero regressions** and receive an HMAC-SHA256 signature.

---

## 📁 Repository Structure

```text
.
├── clawhub.json                      # ClawHub registry root manifest
├── LICENSE                           # MIT License
├── README.md                         # Main documentation (English)
├── README.fr.md                      # Documentation (Français)
├── .gitignore                        # Caches, logs and secret exfiltration guards
├── .github/
│   └── workflows/
│       └── clawhub-publish.yml       # Automated ClawHub publication on release tags
├── tests/
│   └── test_factory_e2e.py           # Comprehensive Pytest E2E & unit test suite
└── skills/
    └── agent-factory/
        ├── SKILL.md                  # OpenClaw & ClawHub Skill specification
        ├── clawhub.json              # Skill package manifest
        ├── references/
        │   └── manifest_schema.json  # Sub-agent JSON validation schema
        ├── dashboard/
        │   ├── app.py                # FastAPI realtime dashboard server
        │   └── static/               # Glassmorphism dark-mode UI (HTML, CSS, JS)
        └── scripts/
            ├── telemetry.py          # Telemetry logging & cluster trigger engine
            ├── clustering_engine.py  # Unsupervised streaming density clustering
            ├── semantic_cache.py     # 0-token semantic caching engine
            ├── synthesizer.py        # Sandboxed generator, prompt compressor & tool pruner
            ├── red_team_fuzzer.py    # Adversarial mutation & jailbreak probe fuzzer
            ├── evaluator.py          # 4D benchmark runner & cryptographic signer
            ├── crypto_signer.py      # HMAC-SHA256 manifest integrity verifier
            ├── security_sandbox.py   # Quotas, rate-limits & circuit breaker
            ├── router.py             # High-speed semantic & canary router
            ├── alerts.py             # Webhook alert dispatcher (Discord, Slack, HTTP)
            └── lifecycle.py          # Production drift supervisor & LRU archiver
```

---

## 🖥️ Real-Time Web Dashboard

The skill includes a modern real-time Web Dashboard (FastAPI + Glassmorphism Dark UI) to monitor active sub-agents, test semantic routing live, and inspect discovered clusters.

```bash
# Launch the dashboard
python3 skills/agent-factory/dashboard/app.py
```
Open **`http://localhost:8000`** in your browser.

---

## 🚀 Publishing Guide: GitHub ➔ ClawHub

### Step 1: Push to GitHub

```bash
# Initialize and commit
git add .
git commit -m "feat: agent factory skill for OpenClaw & ClawHub"

# Link your remote repository and push
git remote add origin https://github.com/<YOUR-USERNAME>/<YOUR-REPO>.git
git branch -M main
git push -u origin main
```

---

### Step 2: Publish to ClawHub

#### Option A: Via ClawHub CLI (Local workflow)
```bash
# 1. Authenticate with your GitHub / ClawHub account
npx clawhub login

# 2. Validate and publish the skill directory
npx clawhub skill publish ./skills/agent-factory
```

#### Option B: Automated via GitHub Actions
Creating a version tag triggers the included GitHub Action to automatically build, validate, and publish your skill to ClawHub:
```bash
git tag v1.0.0
git push origin v1.0.0
```

---

## 🧪 Local Testing & Verification

Run the comprehensive test suite:

```bash
# Run all end-to-end and unit tests
python3 -m pytest -v tests/test_factory_e2e.py
```

---

## 📄 License

Distributed under the [MIT License](LICENSE).
