# Deployment settings for sennoide/pulse

This project is configured for the GitHub Pages project site:
https://sennoide.github.io/pulse/

- `astro.config.mjs` uses `site: 'https://sennoide.github.io'` and `base: '/pulse'`.
- The GitHub Actions workflow intentionally does not enable npm caching because this project does not include a `package-lock.json` yet.
- Keep your local `.env` file and `.git` directory when copying these project files into your existing repository. `.env` is ignored by Git and should never be committed.

After replacing the files, commit and push:

```bash
git add astro.config.mjs .github/workflows/deploy.yml
git commit -m "Fix GitHub Pages base path and deployment workflow"
git push
```

If you also copy the other updated project files, use `git add .` after confirming `.env` remains ignored.
