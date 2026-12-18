# PULSE Astro import fix

This patch fixes the root page imports in `src/pages/index.astro`.

The previous imports used `layouts/...` and `components/...` as if aliases had been configured. No such aliases are configured in this project. The other page routes already use relative imports, so the root page now follows the same convention.

## Apply

Extract this ZIP into the root of the existing PULSE repository and merge/overwrite the file at `src/pages/index.astro`.

Do not replace `.env`, `.git`, or `.github/workflows/fitdays-import.yml`.

Then commit and push to `main`. The GitHub Pages deployment workflow should run again. If it fails at a different step, share that new log.
