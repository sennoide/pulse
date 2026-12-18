# PULSE missing Astro source files fix

The previous import-only patch changed `src/pages/index.astro` but did not add the layout/component files it imports.

## Apply
1. Extract this ZIP into the root of your existing PULSE repository.
2. Merge the `src/` folders and overwrite files if prompted.
3. Confirm the repository now contains:
   - `src/layouts/Base.astro`
   - `src/components/PulseApp.astro`
   - `src/pages/index.astro`
   - `src/pages/journal/index.astro`
   - `src/pages/exercises/index.astro`
   - `src/pages/photos/index.astro`
   - `src/pages/statistics/index.astro`
4. Commit and push to `main`.

Do not replace `.env`, `.git`, or `.github/workflows/fitdays-import.yml`.
The layout imports the existing `src/styles/global.css`; keep that file in place.
