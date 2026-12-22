# Mise en place d'une chaîne CI/CD sécurisée (DevSecOps)

[![EMSI Rabat](https://img.shields.io/badge/EMSI-Rabat%202026--2027-0284c7)]()
[![Module](https://img.shields.io/badge/Module-S%C3%A9curit%C3%A9%20en%20Cloud-16a34a)]()
[![Quality Gate](https://img.shields.io/badge/Quality%20Gate-PASSED-22c55e)]()

> **Projet individuel (100 % solo) — 5ème année Ingénierie Informatique et Réseaux (IIR), Spécialité Cybersécurité et Infrastructures Réseaux (CIR)**  
> - **Étudiant :** Hosni Lahouifi  
> - **Encadrant :** M. Hatim Jaadouni  
> - **Établissement :** École Marocaine des Sciences de l'Ingénieur (EMSI) – Rabat  
> - **Année universitaire :** 2026–2027

---

## 1. Architecture de la chaîne DevSecOps

```mermaid
flowchart LR
  A[Code / Commit] --> B[Pre-commit: Gitleaks, Flake8, Bandit]
  B --> C[Phase 1: CI Base + Docker Build]
  C --> D[Phase 2: Gitleaks + Bandit + Semgrep + Trivy FS]
  D --> E[Phase 3: Hadolint + Trivy Image + Syft SBOM + Cosign OIDC + Checkov IaC]
  E --> F[Phase 4: Deploy Staging Compose + OWASP ZAP DAST]
  F --> G{Phase 6: Quality Gate}
  G -- OK --> H[Artefact signé prêt pour la Prod]
  G -- KO --> I[Blocage automatique]
```

## 2. Résultats mesurés (Avant vs Après DevSecOps)

Toutes les données proviennent directement de [`04_Security_Reports/before_summary.json`](04_Security_Reports/before_summary.json) et [`04_Security_Reports/after_summary.json`](04_Security_Reports/after_summary.json).

| Indicateur | Avant (`v1.0-before-devsecops`) | Après (`v2.0-after-devsecops` / `c07397e`) | Évolution |
| :--- | :---: | :---: | :---: |
| Total d'alertes sécurité | **284** | **6** | **-97,9 %** |
| Bandit (SAST Python) | **6** (`2 HIGH, 3 MED, 1 LOW`) | **0** | **-100 %** |
| Hadolint (Dockerfile) | **1** (`DL3042`) | **0** | **-100 %** |
| Trivy FS (dépendances Python) | **28** (`8 HIGH, 19 MED, 1 LOW`) | **0** | **-100 %** |
| Trivy Image (OS + libs) | **249** (`61 HIGH, 98 MED, 71 LOW, 19 UNKNOWN`) | **6** (`0 CRIT, 0 HIGH, 5 MED, 1 LOW`) | **-97,6 %** |
| CVE Critiques / Hautes (cumul) | **69** | **0** | **-100 %** |
| Taille de l'image Docker | **209,4 MB** | **119,6 MB** | **-42,9 %** |
| SBOM CycloneDX + Signature | Absent | **Syft + Cosign keyless OIDC** | Conforme SLSA |
| Durcissement CI/CD | Tags mutables | **SHA-40, CODEOWNERS, Dependabot, Scorecard, Ruleset `main`** | Conforme |
| Durée totale du pipeline (8 jobs) | — | **2 min 08 s** | Parallélisé |

> **Note sur les 6 alertes résiduelles (`5 MEDIUM, 1 LOW`) :** elles concernent exclusivement le gestionnaire de paquets `pip 24.0` présent dans l'image de base Python Alpine (corrigeables via `pip>=26.2.0` ou suppression de `pip` en fin de build lors d'une itération ultérieure).

## 3. Structure du dépôt

| Dossier | Contenu |
| :--- | :--- |
| `.github/` | Workflows (`devsecops-pipeline.yml`, `scorecard.yml`), `CODEOWNERS`, `dependabot.yml` |
| `01_App_Demo/` | Application **CloudNotes** (Flask + SQLite + Gunicorn + Dockerfile multi-stage Alpine non-root `10001:10001`) |
| `02_Pipeline_CICD/` | `.gitleaks.toml`, `.pre-commit-config.yaml`, `GUIDE_DEVELOPPEUR.md` |
| `03_IaC_Deploy/` | `main.tf` (Terraform AWS durci) + `docker-compose.yml` staging (`read_only`, `cap_drop: ALL`, `no-new-privileges`) |
| `04_Security_Reports/` | Rapports bruts `before_*.json`, `after_*.json` et `dashboard_devsecops.html` |
| `05_Captures_Rapport/` | 15 captures de preuves numérotées (`00` → `14`) |
| `06_Rapport_LaTeX/` | Rapport académique `main.tex` + `main.pdf` compilé (EMSI Rabat) + `SOUTENANCE_JAADOUNI.md` |

## 4. Pile technologique & contrôles

- **CI/CD :** GitHub Actions (runners éphémères, actions épinglées par commit SHA 40 car.)
- **Secrets :** Gitleaks v8.21.2 (`pre-commit` + CI historique Git complet)
- **SAST :** Bandit 1.8.0 + Semgrep 1.95.0 (règles Python/Flask/OWASP Top 10, export SARIF)
- **SCA & Licences :** Trivy v0.77.0 (binaire officiel — mitigation directe de l'incident supply chain `trivy-action` de mars 2026) + Dependabot
- **Conteneurs & Supply Chain :** Hadolint, Trivy image, Syft (SBOM CycloneDX), Sigstore Cosign v3 (keyless OIDC)
- **IaC :** Terraform, Docker Compose durci, Checkov (`terraform`, `dockerfile`, `github_actions`)
- **DAST :** OWASP ZAP Baseline (`ghcr.io/zaproxy/zaproxy:stable`)
- **Gouvernance :** `SECURITY.md`, GitHub Ruleset `protect-main`, `CODEOWNERS`, OpenSSF Scorecard v2.6.0

## 5. Reproduction rapide en local

```powershell
# Lancer l'application durcie (v2.0) via Docker Compose
docker compose -f 03_IaC_Deploy/docker-compose.yml up -d --build
curl.exe http://127.0.0.1:5000/health

# Comparer les tags Git AVANT vs APRES
git diff --stat v1.0-before-devsecops..v2.0-after-devsecops

# Ouvrir le tableau de bord HTML DevSecOps
Start-Process .\04_Security_Reports\dashboard_devsecops.html
```

## 6. Politique de sécurité
Consulter [`SECURITY.md`](SECURITY.md) pour les seuils des Quality Gates, les SLA de correction et la procédure de gestion des faux positifs/exceptions.
