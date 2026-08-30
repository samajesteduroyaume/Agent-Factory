# 🏭 Usine à Sous-Agents pour OpenClaw (Agent Factory)

<p align="center">
  <a href="README.md"><b>English</b></a> •
  <a href="README.fr.md"><b>Français</b></a>
</p>

<p align="center">
  <a href="https://clawhub.ai"><img src="https://img.shields.io/badge/ClawHub-Ready-brightgreen" alt="ClawHub Ready"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License MIT"></a>
  <a href="https://openclaw.ai"><img src="https://img.shields.io/badge/OpenClaw-%E2%89%A50.4.0-purple.svg" alt="Compatibilité OpenClaw"></a>
</p>

Skill officiel **Agent Factory** pour l'écosystème **OpenClaw / ClawHub**. Permet aux orchestrateurs OpenClaw de s'auto-spécialiser en continu : détection autonome des charges récurrentes, génération sandboxée de sous-agents jetables, banc de test 4D comparatif vs baseline, routage sémantique dynamique et surveillance continue des dérives de performance.

---

## 🌟 Architecture & Piliers Fondamentaux

```mermaid
graph TD
    User([Requête Client / Entrée]) --> Router[Routeur Sémantique Vectoriel]
    
    subgraph "Exécution & Télémétrie"
        Router -->|Correspondance Domaine Haute Confiance| SubAgent[Sous-Agent Spécialisé]
        Router -->|Fallback / Hors Périmètre| Generalist[Orchestrateur Généraliste]
        SubAgent --> Telemetry[Collecteur de Télémétrie]
        Generalist --> Telemetry
    end

    subgraph "Pipeline Usine à Agents (Asynchrone)"
        Telemetry --> Trigger[1. Clustering de Charge & Déclencheur]
        Trigger -->|Seuil Dépassé| Synthesizer[2. Synthèse Sandboxée]
        Synthesizer -->|Distillation Prompt + Tool Pruning| Sandbox[3. Banc d'Évaluation 4D]
        Sandbox -->|Succès: >=2 Gains Métriques + 0 Régression| MeshRegistry[4. Registre Mesh & Promotion]
        Sandbox -->|Échec / Faille de Sécurité| Rejected[Rejet / Quarantaine]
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
2. **Moindre Privilège (*Tool Pruning*)** : Les sous-agents reçoivent uniquement le sous-ensemble d'outils strictement nécessaire à leur tâche.
3. **Sandboxing Non-Négociable** : Tout nouveau sous-agent naît dans un environnement isolé sans droit d'écriture en production avant validation.
4. **Banc d'Évaluation 4D Strict** : Un sous-agent n'est promu en production que s'il surpasse la baseline généraliste sur au moins $\ge 2$ métriques (précision, latence, coût token, interventions humaines) avec **0 régression** et 100% de réussite aux tests adversariaux.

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
└── skills/
    └── agent-factory/
        ├── SKILL.md                  # Spécification OpenClaw & ClawHub (Point d'entrée)
        ├── clawhub.json              # Manifeste du package skill
        ├── references/
        │   └── manifest_schema.json  # Schéma JSON de validation des sous-agents
        └── scripts/
            ├── telemetry.py          # Moteur de télémétrie & déclencheur de clusters
            ├── synthesizer.py        # Synthétiseur en sandbox, distillation & élagage d'outils
            ├── evaluator.py          # Banc d'évaluation 4D & tests adversariaux
            ├── router.py             # Routeur sémantique ultra-rapide (cosinus)
            └── lifecycle.py          # Surveillance des dérives de prod & archivage LRU
```

---

## 🚀 Guide de Publication : GitHub ➔ ClawHub

### Étape 1 : Pousser sur GitHub

```bash
# Ajouter et commiter les fichiers
git add .
git commit -m "feat: agent factory skill for OpenClaw & ClawHub"

# Associer votre dépôt distant GitHub et pousser
git remote add origin https://github.com/<VOTRE-USERNAME>/<VOTRE-REPO>.git
git branch -M main
git push -u origin main
```

---

### Étape 2 : Publier sur ClawHub

#### Option A : Via le CLI ClawHub (En local)
```bash
# 1. Se connecter avec votre compte GitHub / ClawHub
npx clawhub login

# 2. Valider et publier le répertoire du skill
npx clawhub skill publish ./skills/agent-factory
```

#### Option B : Publication Automatisée via GitHub Actions
La création d'un tag de version déclenche automatiquement l'action GitHub pour valider et publier le skill sur ClawHub :
```bash
git tag v1.0.0
git push origin v1.0.0
```
> **Note** : Configurez votre secret `CLAWHUB_API_TOKEN` dans **Settings ➔ Secrets and variables ➔ Actions**.

---

### Étape 3 : Installation & Utilisation depuis ClawHub

Une fois publié, n'importe quel utilisateur ou agent OpenClaw peut l'installer directement :

```bash
# Installation via le CLI OpenClaw
openclaw skills install agent-factory

# Ou via le CLI ClawHub
npx clawhub install agent-factory
```

---

## 🧪 Tests Locaux & Validation du Pipeline

Vous pouvez exécuter l'ensemble du cycle de bout en bout en local :

```bash
cd skills/agent-factory

# 1. Générer la télémétrie simulée & analyser les clusters éligibles
python3 scripts/telemetry.py --seed-mock --analyze

# 2. Synthétiser un sous-agent en Sandbox (Distillation + Tool Pruning)
python3 scripts/synthesizer.py

# 3. Lancer le banc d'évaluation 4D & tests adversariaux vs baseline
python3 scripts/evaluator.py --agent-id subagent_invoice_extraction

# 4. Tester le routage sémantique vectoriel
python3 scripts/router.py --prompt "Extract total amount and VAT from supplier invoice #1004"

# 5. Auditer le cycle de vie & surveiller la dérive en production
python3 scripts/lifecycle.py --audit
```

---

## 🛡️ Sécurité & Conformité ClawHub

- **Capacités Scopées** : Les sous-agents n'utilisent que des jetons d'accès restreints à leur domaine.
- **Fallback Garanti** : Toute ambiguïté ou requête hors-domaine bascule immédiatement vers l'orchestrateur généraliste.
- **Immuabilité & Rollback** : Chaque version est versionnée sous `agents/<agent_id>/<version>/` pour permettre un retour arrière instantané.

---

## 📄 Licence

Distribué sous la licence [MIT](LICENSE).
