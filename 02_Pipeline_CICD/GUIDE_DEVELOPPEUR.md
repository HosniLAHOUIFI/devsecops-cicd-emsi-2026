# Guide de Sécurité pour les Développeurs — CloudNotes

Projet DevSecOps EMSI Rabat (2026–2027) • **Hosni Lahouifi** • Module *Sécurité en Cloud* (Encadrant : **M. Hatim Jaadouni**)

---

## 1. Bonnes pratiques avant de committer (Shift Left)
1. **Installer et exécuter les hooks locaux `pre-commit` :**
   ```powershell
   pip install pre-commit
   pre-commit install --config 02_Pipeline_CICD/.pre-commit-config.yaml
   pre-commit run --all-files --config 02_Pipeline_CICD/.pre-commit-config.yaml
   ```
2. **Ne jamais committer de secrets** (`.env`, clés privées `.pem`/`.key`, tokens cloud). Utiliser uniquement des variables d'environnement ou des secrets chiffrés GitHub.
3. **Fin de ligne et encodage :** respecter `.gitattributes` (UTF-8 sans BOM, fins de ligne `LF`, saut de ligne final POSIX).

## 2. Pré-contrôle local identique à la CI
Avant de pousser une modification applicative, valider localement le lint et les tests dans un conteneur identique au runner CI :
```powershell
docker run --rm -v "${PWD}/01_App_Demo:/app" -w /app python:3.11-slim bash -c `
  "pip install -q -r requirements.txt -r requirements-dev.txt && flake8 . && python -m pytest -v"
```

## 3. Comprendre un blocage du Quality Gate
- **Échec `Gitleaks` :** révoquer immédiatement le secret exposé, puis le retirer du code et purger l'historique Git si nécessaire. Ne jamais simplement le supprimer dans un commit suivant.
- **Échec `Bandit / Semgrep` :** utiliser des requêtes SQL paramétrées, `SHA-256` minimum, `secrets.token_hex()`, `debug=False` et `tempfile.gettempdir()` au lieu de `/tmp` en dur.
- **Échec `Trivy FS / Image` :** mettre à jour le paquet concerné dans `01_App_Demo/requirements.txt` (ou dans le `Dockerfile` Alpine pour les paquets système / build). Vérifier également les Pull Requests ouvertes par **Dependabot**.
- **Échec `Hadolint / Checkov` :** conserver l'utilisateur numérique non-root (`USER 10001:10001`), `--no-cache-dir`, `HEALTHCHECK` en notation JSON, aucun bucket S3 public ni port SSH ouvert dans Terraform.
- **Échec `OWASP ZAP` :** maintenir les fichiers CSS/JS externalisés (`static/`) et les en-têtes stricts (`CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`).

## 4. Gestion des exceptions et faux positifs
Toute exception doit être justifiée techniquement, approuvée par le `CODEOWNER` (`@HosniLAHOUIFI`), et limitée à **30 jours maximum** (cf. [`../SECURITY.md`](../SECURITY.md)). Aucune alerte ne doit être masquée silencieusement.

## 5. Workflow Git attendu
1. Créer une branche dédiée (`git checkout -b feat/ma-feature`).
2. Pousser et ouvrir une **Pull Request** vers `main` (le Ruleset `protect-main` bloque les suppressions et les force-pushes).
3. S'assurer que les **8 jobs CI/CD** et le **`Phase 6 - Quality Gate (Enforced)`** sont au vert avant toute fusion.
