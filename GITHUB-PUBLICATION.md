# GitHub Publication Guide — NaaB Security Checklist

## Repository Details

- **Repository name:** `naab-security-checklist`
- **Default branch:** `main`
- **Origin remote:** configured (`https://github.com/NaaBTech/naab-security-checklist.git`)

## 1. Create an Empty GitHub Repository

1. Go to <https://github.com/new>
2. Repository name: `naab-security-checklist`
3. Description: "Comprehensive open-source security checklists covering 20 security domains, with verifiable requirements, assessment procedures, and traceable standards references."
4. Choose visibility (public or private).
5. **Do not** initialize with README, .gitignore, or license (the repository already has these).
6. Click "Create repository".

## 2. Connect and Push

```bash
git remote add origin https://github.com/<OWNER>/naab-security-checklist.git
git push -u origin main
git push origin --tags
```

Replace `<OWNER>` with your GitHub username or organization.

## 3. Configure GitHub Pages

1. Go to Settings → Pages.
2. Source: "Deploy from a branch".
3. Branch: `main`, folder: `/docs` or use the MkDocs workflow.
4. The repository includes `.github/workflows/` for CI.

## 4. Verify GitHub Actions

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
- Do not create a public repository without an explicit visibility decision.
- All commit history must be preserved.
- The `.invalid` email in Git author identity may affect GitHub attribution.
  Configure a valid email with `git config user.email "your@email.com"` for
  future commits.
