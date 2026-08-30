# 🏭 Agent Factory for OpenClaw

<p align="center">
  <a href="README.md"><b>English</b></a> •
  <a href="README.fr.md"><b>Français</b></a>
</p>

<p align="center">
  <a href="https://clawhub.ai"><img src="https://img.shields.io/badge/ClawHub-Ready-brightgreen" alt="ClawHub Ready"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License MIT"></a>
  <a href="https://openclaw.ai"><img src="https://img.shields.io/badge/OpenClaw-%E2%89%A50.4.0-purple.svg" alt="OpenClaw Compatibility"></a>
</p>

Official **Agent Factory** skill for the **OpenClaw / ClawHub** ecosystem. Enables OpenClaw orchestrators to continuously self-specialize by autonomously detecting recurring workloads, generating sandboxed disposable sub-agents, benchmarking them against generalist baselines, routing tasks dynamically, and tracking lifecycle drift.

---

## 🌟 Core Architecture & Pillars

```mermaid
graph TD
    User([Task / User Prompt]) --> Router[Semantic Vector Router]
    
    subgraph "Execution & Telemetry"
        Router -->|High Confidence Domain Match| SubAgent[Specialized Sub-Agent]
        Router -->|Fallback / Out of Scope| Generalist[Generalist Orchestrator]
        SubAgent --> Telemetry[Telemetry Collector]
        Generalist --> Telemetry
    end

    subgraph "Agent Factory Pipeline (Async)"
        Telemetry --> Trigger[1. Workload Clustering & Trigger]
        Trigger -->|Threshold Exceeded| Synthesizer[2. Sandboxed Synthesis]
        Synthesizer -->|Prompt Distillation + Tool Pruning| Sandbox[3. 4D Benchmark Gate]
        Sandbox -->|Pass: >=2 Metric Gains + 0 Regression| MeshRegistry[4. Mesh Registry & Promotion]
        Sandbox -->|Fail / Security Breach| Rejected[Rejection / Quarantine]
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
2. **Least Privilege (Tool Pruning)**: Sub-agents only receive the exact subset of tools required for their cluster, not the full tool mesh.
3. **Non-Negotiable Sandboxing**: Every sub-agent is initialized in a restricted sandbox without production write privileges until fully benchmarked.
4. **Strict 4D Decision Gate**: A candidate sub-agent is only promoted if it beats the generalist baseline on $\ge 2$ metrics (Accuracy, Latency, Token Cost, Human Corrections) with **zero regressions** and 100% adversarial security compliance.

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
└── skills/
    └── agent-factory/
        ├── SKILL.md                  # OpenClaw & ClawHub Skill specification
        ├── clawhub.json              # Skill package manifest
        ├── references/
        │   └── manifest_schema.json  # Sub-agent JSON validation schema
        └── scripts/
            ├── telemetry.py          # Telemetry logging & cluster trigger engine
            ├── synthesizer.py        # Sandboxed generator, prompt compressor & tool pruner
            ├── evaluator.py          # 4D benchmark runner & adversarial security gate
            ├── router.py             # High-speed semantic cosine router
            └── lifecycle.py          # Production drift supervisor & LRU archiver
```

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
> **Note**: Add your `CLAWHUB_API_TOKEN` secret under **Repository Settings ➔ Secrets and variables ➔ Actions**.

---

### Step 3: Installation & Usage from ClawHub

Once published, any OpenClaw user or autonomous agent can install and use it directly:

```bash
# Install via OpenClaw CLI
openclaw skills install agent-factory

# Or via ClawHub CLI
npx clawhub install agent-factory
```

---

## 🧪 Local Testing & Verification

Run the complete pipeline end-to-end locally:

```bash
cd skills/agent-factory

# 1. Seed mock telemetry & analyze eligible task clusters
python3 scripts/telemetry.py --seed-mock --analyze

# 2. Synthesize a sandboxed sub-agent (Prompt distillation + Tool pruning)
python3 scripts/synthesizer.py

# 3. Execute 4D benchmark & adversarial tests against generalist baseline
python3 scripts/evaluator.py --agent-id subagent_invoice_extraction

# 4. Test semantic cosine routing
python3 scripts/router.py --prompt "Extract total amount and VAT from supplier invoice #1004"

# 5. Run production lifecycle audit & drift check
python3 scripts/lifecycle.py --audit
```

---

## 🛡️ Security & ClawHub Compliance

- **Scoped Capabilities**: Sub-agents operate with scoped domain tokens only.
- **Fail-Safe Fallback**: Any out-of-scope query or ambiguity triggers an immediate fallback to the generalist orchestrator.
- **Immutability & Rollback**: Every version manifest is stored under `agents/<agent_id>/<version>/` for instant rollbacks.

---

## 📄 License

Distributed under the [MIT License](LICENSE).
