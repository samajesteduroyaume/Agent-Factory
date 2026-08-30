# 🏭 Usine à Sous-Agents pour OpenClaw (Agent Factory)

[![ClawHub](https://img.shields.io/badge/ClawHub-Ready-brightgreen)](https://clawhub.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![OpenClaw Compatibility](https://img.shields.io/badge/OpenClaw-%E2%89%A50.4.0-purple.svg)](https://openclaw.ai)

Ce repository héberge le skill officiel **Agent Factory** pour l'écosystème **OpenClaw / ClawHub**, prêt à être publié sur GitHub puis déployé sur **ClawHub**.

---

## 🌟 Vue d'ensemble

Le skill **Agent Factory** permet à l'orchestrateur OpenClaw de s'auto-spécialiser en continu :
1. **Détection du besoin** : Télémétrie et détection automatique des clusters de tâches récurrentes coûteuses.
2. **Génération sandboxée** : Distillation du prompt, réduction stricte aux seuls outils nécessaires (*tool pruning*) et isolation sans permissions réelles.
3. **Banc d'évaluation 4D** : Comparatif vs baseline généraliste ($\ge 2$ métriques gagnantes, 0 régression) et passage obligatoire des tests adversariaux.
4. **Mise en service & Routage** : Enregistrement dans le mesh OpenClaw et routage sémantique ultra-rapide par similarité cosinus.
5. **Cycle de vie & Drift** : Surveillance continue, auto-pause/rollback en cas de dérive et archivage LRU.

---

## 📁 Architecture du Dépôt

```text
.
├── clawhub.json                      # Manifeste de publication ClawHub (racine)
├── LICENSE                           # Licence open-source MIT
├── README.md                         # Documentation & guide de publication
├── .gitignore                        # Exclusion des fichiers temporaires & télémétrie locale
├── .github/
│   └── workflows/
│       └── clawhub-publish.yml       # Déploiement automatique sur ClawHub via GitHub Actions
└── skills/
    └── agent-factory/
        ├── SKILL.md                  # Spécification OpenClaw & ClawHub (Entrypoint)
        ├── clawhub.json              # Manifeste du package skill
        ├── references/
        │   └── manifest_schema.json  # Schéma JSON des sous-agents
        └── scripts/
            ├── telemetry.py          # Télémétrie et déclencheur de clusters
            ├── synthesizer.py        # Synthétiseur de sous-agents en sandbox
            ├── evaluator.py          # Banc d'évaluation 4D & tests adversariaux
            ├── router.py             # Routeur sémantique vectoriel
            └── lifecycle.py          # Détection de dérive, rollback et archivage
```

---

## 🚀 Guide de Publication : GitHub ➔ ClawHub

### Étape 1 : Pousser sur GitHub

```bash
# 1. Ajouter tous les fichiers au commit initial
git add .
git commit -m "feat: initial commit of Agent Factory skill for OpenClaw & ClawHub"

# 2. Lier votre repository GitHub distant
git remote add origin https://github.com/<VOTRE-USERNAME>/<VOTRE-REPO>.git
git branch -M main
git push -u origin main
```

---

### Étape 2 : Publication sur ClawHub

#### Option A : Via le CLI ClawHub (Recommandé en local)
```bash
# 1. Se connecter avec votre compte GitHub / ClawHub
npx clawhub login

# 2. Valider et publier le skill
npx clawhub skill publish ./skills/agent-factory
```

#### Option B : Publication Automatisée via GitHub Actions
Chaque fois que vous créez un tag de version (ex: `v1.0.0`), le workflow GitHub Actions valide et publie automatiquement votre skill sur ClawHub :
```bash
git tag v1.0.0
git push origin v1.0.0
```
*(N'oubliez pas d'ajouter votre secret `CLAWHUB_API_TOKEN` dans les paramètres de votre dépôt GitHub).*

---

### Étape 3 : Installation & Utilisation depuis ClawHub

Une fois publié sur ClawHub, n'importe quel utilisateur ou agent OpenClaw peut l'installer directement :

```bash
# Installation via le CLI OpenClaw
openclaw skills install agent-factory

# Ou via ClawHub CLI
npx clawhub install agent-factory
```

---

## 🧪 Test Local & Validation du Pipeline

Vous pouvez exécuter et vérifier le cycle complet en local avant publication :

```bash
cd skills/agent-factory

# 1. Simuler la télémétrie & analyser les charges éligibles
python3 scripts/telemetry.py --seed-mock --analyze

# 2. Synthétiser le sous-agent en Sandbox
python3 scripts/synthesizer.py

# 3. Lancer le banc d'évaluation 4D & tests adversariaux
python3 scripts/evaluator.py --agent-id subagent_invoice_extraction

# 4. Tester le routage sémantique
python3 scripts/router.py --prompt "Extract total amount and VAT from invoice #1004"

# 5. Auditer le cycle de vie & détecter la dérive
python3 scripts/lifecycle.py --audit
```

---

## 🛡️ Règles de Sécurité & Conformité ClawHub

- **Sandboxing strict** : Tous les sous-agents naissent avec `status: "sandbox"` et sans permissions d'écriture.
- **Principe du moindre privilège** : Uniquement les outils strictement validés sont délégués (*Tool Pruning*).
- **Zéro fuite d'identifiants** : Les configurations locales sensibles et les logs d'exécution sont exclus via `.gitignore`.
