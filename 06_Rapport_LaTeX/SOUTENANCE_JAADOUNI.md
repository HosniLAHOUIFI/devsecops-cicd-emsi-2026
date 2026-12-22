# Fiche de Soutenance & Démo Live (5 min) — M. Jaadouni

**Étudiant :** Hosni Lahouifi (5ème année IIR — CIR) • **EMSI Rabat** • **Module : Sécurité en Cloud** (2026–2027) • **Encadrant :** M. Hatim Jaadouni

---

## 1. Onglets à ouvrir AVANT d'entrer en salle
1. Dépôt GitHub : `https://github.com/HosniLAHOUIFI/devsecops-cicd-emsi-2026`
2. Onglet **Actions** → Run vert **`c07397e` (8/8 jobs, 2m 08s)** ET Run rouge **`#17` (Quality Gate bloqué)**
3. Onglet **Security → Code scanning** (alertes SARIF centralisées)
4. Onglet **Pull requests** (PR automatiques **Dependabot**)
5. Fichier local ouvert : `04_Security_Reports\dashboard_devsecops.html`
6. Rapport PDF prêt : `06_Rapport_LaTeX\main.pdf`
7. Docker Desktop lancé (port 5000 libre)

---

## 2. Scénario de démo live (5 minutes chrono)

| Temps | Action | Ce que tu dis à M. Jaadouni |
| :---: | :--- | :--- |
| **0:00 – 0:45** | Montrer le **Dashboard HTML** (`-97,9 %`, `284 → 6`, `0 CRIT/HIGH`, `-42,9 %` taille image). | « Voici la synthèse mesurée entre la baseline vulnérable `v1.0` et la version durcie `v2.0` : 97,9 % d'alertes éliminées, aucune faille HIGH/CRITICAL restante. » |
| **0:45 – 1:45** | Montrer l'onglet **Actions → Run vert `c07397e`** (8 jobs en 2m 08s). Ouvrir rapidement Phase 3 (Syft + Cosign OIDC). | « Chaque commit exécute 8 jobs orchestrés en parallèle : CI base, Gitleaks, Bandit/Semgrep, Trivy FS, Hadolint/Trivy Image/SBOM CycloneDX/Cosign OIDC, Checkov IaC, déploiement staging Compose + ZAP DAST, puis Quality Gate. » |
| **1:45 – 2:45** | Montrer le **Run rouge `#17`**. | « Preuve réelle que le Quality Gate bloque : il a arrêté ce commit à cause de `CVE-2026-23949`, `CVE-2026-24049`, Bandit `B108` et deux règles Hadolint. Après correction, tout repasse au vert. » |
| **2:45 – 3:45** | Montrer **Security → Code scanning**, **Dependabot PRs** et **Settings → Rules (`protect-main`)**. | « Les alertes sont centralisées en SARIF ; la chaîne est elle-même durcie : SHA-pinning 40 caractères, `CODEOWNERS`, Dependabot hebdomadaire, OpenSSF Scorecard et protection de branche. » |
| **3:45 – 5:00** | *(Optionnel bonus)* Lancer l'app en direct : `docker compose -f 03_IaC_Deploy/docker-compose.yml up -d` puis montrer `http://127.0.0.1:5000` (badge vert `v2.0`). | « L'application tourne ici en conteneur non-root `10001:10001`, filesystem `read_only`, `cap_drop: ALL`, sous Gunicorn avec CSP stricte. » |

---

## 3. Les 12 questions probables de M. Jaadouni + Réponses courtes

1. **Différence entre SAST, SCA et DAST ?**  
   *SAST* (Bandit/Semgrep) analyse notre propre code source sans l'exécuter. *SCA* (Trivy fs/Dependabot) vérifie les CVE et licences des dépendances tierces. *DAST* (OWASP ZAP) attaque l'application en cours d'exécution pour détecter les failles HTTP/runtime.
2. **Pourquoi avoir choisi GitHub Actions au lieu de GitLab CI ou SonarQube local ?**  
   Runners éphémères isolés, zéro serveur lourd local, gratuit sur dépôt public pour Code Scanning SARIF, OpenSSF Scorecard, Dependabot, Branch Rulesets et OIDC natif.
3. **Comment empêches-tu les attaques supply chain dans ton propre pipeline ?**  
   Épinglage de toutes les actions par **commit SHA immuable (40 car.)**, utilisation directe des binaires officiels (suite à l'**incident réel `trivy-action` de mars 2026**), moindre privilège (`permissions: contents: read` par défaut) et audit continu **OpenSSF Scorecard**.
4. **C'est quoi un SBOM et pourquoi CycloneDX ?**  
   C'est la liste exhaustive des composants/librairies embarqués dans l'image (*Software Bill of Materials*), générée ici par **Syft** au format **CycloneDX**. En cas de nouvelle CVE critique (type Log4Shell), on sait en 2 secondes si l'application est impactée.
5. **Comment fonctionne Cosign keyless OIDC ?**  
   Au lieu de stocker une clé privée statique dans GitHub Secrets, le runner s'authentifie via **OIDC** auprès de Sigstore (**Fulcio**) qui émet un certificat éphémère lié à l'identité exacte du workflow, et enregistre la preuve dans le journal immuable **Rekor**.
6. **Quelle est la différence entre `exit-code 0` (audit) et `Quality Gate Enforced` ?**  
   En début de projet, on démarre en mode *audit* pour mesurer la dette sans bloquer l'équipe (`v1.0`). Une fois la baseline assainie, on passe en mode *enforced* (`v2.0`) bloquant toute vulnérabilité `CRITICAL/HIGH` fixable, comme prouvé dans le run `#17`.
7. **Comment gères-tu les faux positifs ?**  
   Via une procédure documentée dans `SECURITY.md` : justification technique obligatoire, revue `CODEOWNER`, expiration maximale 30 jours. Jamais de suppression silencieuse.
8. **Pourquoi un `USER 10001:10001` et `read_only: true` dans Docker ?**  
   Si un attaquant exploite une faille dans l'app, il ne dispose pas des droits `root` (`USER 10001`), aucune capability Linux (`cap_drop: ALL`) et ne peut pas modifier les fichiers applicatifs (`read_only: true`, seul `/tmp` en `tmpfs` est inscriptible).
9. **Pourquoi as-tu choisi `python:3.11-alpine` en multi-stage ?**  
   Séparation entre l'environnement de build et le runtime minimal : surface d'attaque fortement réduite (`249 → 6` CVE) et image **42,9 % plus légère** (`209,4 → 119,6 MB`).
10. **Et les 6 alertes résiduelles dans Trivy Image (`5 MEDIUM, 1 LOW`) ?**  
    Elles viennent toutes de `pip 24.0` dans l'image de base Alpine (`CVE-2025-8869`, `CVE-2026-13346`, etc.). Une mise à niveau vers `pip>=26.2.0` ou la suppression de `pip` dans le stage final permettra de descendre à **0/0**.
11. **Pourquoi `Gitleaks` tourne-t-il avec `fetch-depth: 0` ?**  
    Parce qu'un secret supprimé dans un dernier commit **reste lisible dans l'historique Git**. Scanner tout l'historique garantit qu'aucune fuite passée ne subsiste.
12. **Quelles améliorations en entreprise à grande échelle ?**  
    Orchestration Kubernetes (**k3s**) + **Argo CD** (GitOps), politiques d'admission **OPA Gatekeeper / Kyverno** vérifiant la signature Cosign, **HashiCorp Vault** pour la rotation dynamique des secrets, et agrégation **DefectDojo / Grafana**.
