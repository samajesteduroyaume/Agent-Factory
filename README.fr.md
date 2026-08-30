# 🏭 Usine à Sous-Agents pour OpenClaw (Agent Factory)

<p align="center">
  <a href="README.md"><b>English</b></a> •
  <a href="README.fr.md"><b>Français</b></a>
</p>

<p align="center">
  <a href="https://clawhub.ai"><img src="https://img.shields.io/badge/ClawHub-Ready-brightgreen" alt="ClawHub Ready"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License MIT"></a>
  <a href="https://openclaw.ai"><img src="https://img.shields.io/badge/OpenClaw-%E2%89%A50.4.0-purple.svg" alt="Compatibilité OpenClaw"></a>
  <a href="tests"><img src="https://img.shields.io/badge/Tests-7%20R%C3%A9ussis-success" alt="Tests Réussis"></a>
</p>

Skill officiel **Agent Factory** pour l'écosystème **OpenClaw / ClawHub**. Permet aux orchestrateurs OpenClaw de s'auto-spécialiser en continu : détection autonome des charges récurrentes, génération sandboxée de sous-agents jetables, banc de test 4D avec Red Teaming adversarial, cache sémantique à 0 token, routage sémantique dynamique et surveillance continue des dérives de performance.

---

## 🌟 Architecture & Piliers Fondamentaux

```mermaid
graph TD
    User([Requête Client / Entrée]) --> Cache{Cache Sémantique >0.98}
    Cache -->|Succès Cache| FastReturn[Réponse Instantanée 0 Tokens]
    Cache -->|Échec Cache| Router[Routeur Sémantique & Canary]
    
    subgraph "Exécution & Télémétrie"
        Router -->|Correspondance Domaine Haute Confiance| SubAgent[Sous-Agent Spécialisé]
        Router -->|Fallback / Hors Périmètre| Generalist[Orchestrateur Généraliste]
        SubAgent --> Sandbox[Sandbox Sécurité & Circuit Breaker]
        Sandbox --> Telemetry[Collecteur de Télémétrie]
        Generalist --> Telemetry
    end

    subgraph "Pipeline Usine à Agents (Asynchrone)"
        Telemetry --> StreamCluster[1. Clustering Streaming Non-Supervisé]
        StreamCluster -->|Seuil Dépassé| Synthesizer[2. Synthèse Sandboxée & Tool Pruning]
        Synthesizer --> RedTeam[3. Red Teaming Adversarial & Banc 4D]
        RedTeam -->|Succès: >=2 Gains + 0 Régression| Signer[Signataire Cryptographique HMAC]
        Signer --> MeshRegistry[4. Registre Mesh & Alertes Webhook]
        RedTeam -->|Échec / Faille Sécurité| Rejected[Rejet / Quarantaine]
    end

    subgraph "Gestion du Cycle de Vie"
        Telemetry --> Lifecycle[5. Moniteur de Dérive & Archivage LRU]
        Lifecycle -->|Dérive Détectée| Rollback[Pause / Rollback Automatique]
        Lifecycle -->|Inactivité Prolongée| Archive[Archivage Stockage Froid]
        Rollback --> MeshRegistry
        Archive --> MeshRegistry
    end
```

### Principes Clés

1. **Souveraineté de l'Orchestrateur** : L'orchestrateur n'est jamais remplacé ; il demeure le décideur suprême. Les sous-agents sont des outils spécialisés jetables, pas des successeurs.
2. **Cache Sémantique à 0 Token** : Les requêtes quasi-identiques ($> 0.98$ de similarité cosinus) sont servies immédiatement depuis le cache sans consommer de tokens LLM.
3. **Moindre Privilège (*Tool Pruning*)** : Les sous-agents reçoivent uniquement le sous-ensemble d'outils strictement nécessaire à leur tâche.
4. **Sandboxing Non-Négociable & Red Teaming** : Tout sous-agent est éprouvé par des attaques adversariales (jailbreaks, corruptions de format) avant de pouvoir être promu.
5. **Banc d'Évaluation 4D & Signature Cryptographique** : Un sous-agent n'est promu que s'il surpasse la baseline généraliste sur au moins $\ge 2$ métriques avec **0 régression**, validé par une signature HMAC-SHA256.

---

## 📁 Structure du Dépôt

```text
.
├── clawhub.json                      # Manifeste racine du registre ClawHub
├── LICENSE                           # Licence open-source MIT
├── README.md                         # Documentation principale (English)
├── README.fr.md                      # Documentation (Français)
├── .gitignore                        # Exclusion des caches, logs et fuites de clés
├── .github/
│   └── workflows/
│       └── clawhub-publish.yml       # Déploiement automatique sur ClawHub via GitHub Actions
├── tests/
│   └── test_factory_e2e.py           # Suite complète de tests unitaires & d'intégration Pytest
└── skills/
    └── agent-factory/
        ├── SKILL.md                  # Spécification OpenClaw & ClawHub (Point d'entrée)
        ├── clawhub.json              # Manifeste du package skill
        ├── references/
        │   └── manifest_schema.json  # Schéma JSON de validation des sous-agents
        ├── dashboard/
        │   ├── app.py                # Serveur FastAPI pour le Dashboard temps réel
        │   └── static/               # Interface Web Glassmorphism (HTML, CSS, JS)
        └── scripts/
            ├── telemetry.py          # Moteur de télémétrie & déclencheur de clusters
            ├── clustering_engine.py  # Clustering dynamique non-supervisé en streaming
            ├── semantic_cache.py     # Cache sémantique 0-token
            ├── synthesizer.py        # Synthétiseur en sandbox & élagage d'outils
            ├── red_team_fuzzer.py    # Fuzzer adversarial & sondes d'injection
            ├── evaluator.py          # Banc d'évaluation 4D & signature cryptographique
            ├── crypto_signer.py      # Signature HMAC-SHA256 & vérification d'intégrité
            ├── security_sandbox.py   # Quotas, limitation de débit & Circuit Breaker
            ├── router.py             # Routeur sémantique vectoriel & déploiement Canary
            ├── alerts.py             # Dispatcher d'alertes Webhook (Discord, Slack, HTTP)
            └── lifecycle.py          # Surveillance des dérives de prod & archivage LRU
```

---

## 🖥️ Dashboard Web Temps Réel

Le skill inclut une interface Web temps réel complète (FastAPI + Dark UI Glassmorphism) pour visualiser l'état du mesh, tester le routage sémantique en direct et déclencher des cycles d'auto-spécialisation.

```bash
# Lancer le serveur du Dashboard
python3 skills/agent-factory/dashboard/app.py
```
Accédez à l'interface sur **`http://localhost:8000`**.

---

## 🚀 Guide de Publication : GitHub ➔ ClawHub

### Étape 1 : Pousser sur GitHub

```bash
git add .
git commit -m "feat: agent factory skill for OpenClaw & ClawHub"

git remote add origin https://github.com/<VOTRE-USERNAME>/<VOTRE-REPO>.git
git branch -M main
git push -u origin main
```

---

### Étape 2 : Publier sur ClawHub

#### Option A : Via le CLI ClawHub (En local)
```bash
# 1. Connexion avec votre compte
npx clawhub login

# 2. Publication du skill
npx clawhub skill publish ./skills/agent-factory
```

#### Option B : Publication Automatisée via GitHub Actions
```bash
git tag v1.0.0
git push origin v1.0.0
```

---

## 🧪 Tests Automatisés & Vérification

Exécutez la suite de tests complète :

```bash
python3 -m pytest -v tests/test_factory_e2e.py
```

---

## 📄 Licence

Distribué sous la licence [MIT](LICENSE).
