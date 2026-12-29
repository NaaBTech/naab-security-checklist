# GitHub Publication Guide — NaaB Security Checklist

> **Status:** the repository is already public and GitHub Pages is live (see
> "Important Notes" below). Sections 1–4 record the completed initial publication
> steps and are retained as a historical record / re-creation guide; sections 5–6
> and "Important Notes" remain current guidance.

## Repository Details

- **Repository name:** `naab-security-checklist`
- **Default branch:** `main`
- **Origin remote:** configured (`https://github.com/NaaBTech/naab-security-checklist.git`)

## 1. Create an Empty GitHub Repository (completed — historical)

1. Go to <https://github.com/new>
2. Repository name: `naab-security-checklist`
3. Description: "Comprehensive open-source security checklists covering 20 security domains, with verifiable
  requirements, assessment procedures, and traceable standards references."
4. Choose visibility (public or private).
5. **Do not** initialize with README, .gitignore, or license (the repository already has these).
6. Click "Create repository".

## 2. Connect and Push (completed — historical)

```bash
git remote add origin https://github.com/<OWNER>/naab-security-checklist.git
git push -u origin main
git push origin --tags
```

Replace `<OWNER>` with your GitHub username or organization.

## 3. Configure GitHub Pages (completed — historical)

1. Go to Settings → Pages.
2. Source: "GitHub Actions". (The `Documentation` workflow builds the site with
   MkDocs and deploys the built `site/` artefact; do not select "Deploy from a
   branch", which would publish the raw Markdown source under `/docs`.)
3. The repository includes `.github/workflows/` for CI.

## 4. Verify GitHub Actions (completed — historical)

1. Go to Actions tab.
2. Verify that workflow files are recognized.
3. Run the validation workflow manually if needed.

## 5. Branch Protection (Recommended)

1. Go to Settings → Branches → Add rule.
2. Branch name pattern: `main`.
3. Enable "Require a pull request before merging".
4. Enable "Require status checks to pass before merging".
5. Select the validation checks.

## 6. Security Alerts

1. Go to Settings → Security.
2. Enable "Dependabot alerts" and "Dependabot security updates".
3. Enable "Secret scanning" if available.

## Important Notes

- Remote `origin` is configured for `https://github.com/NaaBTech/naab-security-checklist.git`. Do not force push.
- **Publication Status:** The repository is **`public`** with GitHub Pages live at
  <https://naabtech.github.io/naab-security-checklist/> (`build_type: workflow`), secret
  scanning + push protection enabled, and Code Scanning configured via custom
  `.github/workflows/codeql.yml` (default setup disabled).
- **Hold `v1.0.0` Releases Until Ready:** All checklists/profiles remain at `Draft / Authoring Complete` (do
  not cut a `v1.0.0` production release tag) until:
  1. All 20 domains (`01`–`20`) are authored at `Draft / Authoring Complete` (complete).
  2. Independent technical review promotes target checklists from `Authoring Complete` to `Published` (see
    `docs/00-overview/technical-review-tracker.md`).
  3. All 8 strict validation gates (`validate-checklists.py --strict`, `pytest`, `mkdocs build --strict`,
    `check-markdown.py`, `check-links.py`, `build-registry.py --check`, `build-nav.py --check`,
    `check-workflows.py`) pass cleanly.
- All commit history must be preserved.
- Author identity checks: active commits use the configured local identity (`git config user.name` / `git
  config user.email`); older Phase 0–3 bootstrap commits retain `.invalid` metadata in history. Verify `git
  config user.email` before any release tag.
- Line endings are normalized to LF (`\n`) via `.gitattributes` across Markdown, CSV, YAML, and Python files.
