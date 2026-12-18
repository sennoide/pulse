# Restore automatic GitHub Pages deployment

This patch adds `.github/workflows/deploy.yml`. It builds the Astro project and deploys
`dist/` to GitHub Pages whenever a commit is pushed to `main`, and also supports
manual runs from the Actions tab.

## Apply

1. Extract this ZIP into the root of the existing `pulse` repository, merging folders.
2. Do not replace `.git` or `.env`.
3. Commit and push `.github/workflows/deploy.yml` to `main`.
4. In GitHub, open Settings → Pages and set **Build and deployment → Source** to
   **GitHub Actions**.
5. Open Actions and confirm **Deploy PULSE to GitHub Pages** completes successfully.

The workflow expects the existing Astro `package.json` and `astro.config.mjs`.
It does not change Fitdays workflows, Supabase migrations, secrets, or application code.
