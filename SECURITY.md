# Politique de Sécurité du Pipeline DevSecOps (EMSI Rabat 2026–2027)

- **Projet :** Mise en place d'une chaîne CI/CD sécurisée (DevSecOps)
- **Auteur :** Hosni Lahouifi (5ème année IIR — CIR)
- **Encadrant :** M. Hatim Jaadouni
- **Module :** Sécurité en Cloud

## 1. Seuils bloquants (Quality Gates)

| Contrôle | Outil | Seuil bloquant (Mode Enforced) | SLA de correction |
| :--- | :--- | :--- | :--- |
| Secrets | Gitleaks | **0 secret** autorisé (toute sévérité) | Immédiat (< 2 h + révocation) |
| SAST | Bandit / Semgrep | **0 HIGH / CRITICAL** | < 48 h (HIGH), < 24 h (CRITICAL) |
| SCA & Licences | Trivy (`fs`) | **0 CRITICAL / HIGH** (avec correctif dispo) | < 72 h (HIGH), < 24 h (CRITICAL) |
| Conteneur | Hadolint / Trivy (`image`) | **0 CRITICAL / HIGH** fixable + non-root obligatoire | < 48 h |
| IaC | Checkov (Terraform / Dockerfile) | **0 échec critique** (public S3, SSH 0.0.0.0/0, root) | < 72 h |
| DAST | OWASP ZAP Baseline | **0 alerte HIGH** (CSP/headers vérifiés) | < 7 jours (MEDIUM), < 48 h (HIGH) |
| Intégrité Supply Chain | Syft + Cosign OIDC | SBOM CycloneDX généré + signature vérifiée | Obligatoire avant déploiement |

## 2. Stratégie progressive (Audit → Enforced)
1. **Baseline (AVANT)** : tous les scanners tournent en mode *audit* (alertes non bloquantes) afin de cartographier la dette sécurité initiale.
2. **Durcissement (APRÈS)** : une fois les correctifs appliqués, le job **Quality Gate** bloque automatiquement toute livraison non conforme.

## 3. Gestion des faux positifs & exceptions
- Aucune vulnérabilité ne peut être ignorée silencieusement dans le code.
- Toute exception doit être **documentée**, **justifiée** (analyse d'impact/exploitabilité), **approuvée** par le `CODEOWNER` (`@HosniLAHOUIFI`), et **datée** (durée maximale : 30 jours via `.trivyignore` ou commentaire `# nosec` explicite).
- Les faux positifs confirmés sont réexaminés à chaque revue mensuelle.

## 4. Durcissement de la chaîne CI/CD (OWASP Top 10 CI/CD)
- **Moindre privilège :** `permissions: contents: read` par défaut, droits étendus (`security-events: write`, `id-token: write`) uniquement sur les jobs qui en ont besoin.
- **Immutabilité :** toutes les GitHub Actions tierces sont épinglées par **commit SHA (40 caractères)** ; Trivy, Gitleaks, Hadolint, Syft et Cosign proviennent de leurs binaires officiels.
- **Zero static secrets :** signature **Sigstore Cosign keyless via OIDC** (certificats éphémères Fulcio + journal Rekor).
- **Gouvernance :** `CODEOWNERS`, Dependabot hebdomadaire, protection de branche `main` et audit **OpenSSF Scorecard**.

## 5. Signalement d'une vulnérabilité
Ouvrir une **Private Vulnerability Reporting** (onglet *Security*) sur ce dépôt. Ne jamais publier de secret ni d'exploit dans une Issue publique.
