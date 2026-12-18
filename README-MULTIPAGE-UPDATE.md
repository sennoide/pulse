# PULSE multi-page + Fitdays display update

This package is a repository-root update based on the supplied `pulse-main.zip`.

## What's changed

- Added real static Astro routes:
  - `/pulse/` — Overview and daily workout logging
  - `/pulse/journal/` — Training journal
  - `/pulse/exercises/` — Exercise library
  - `/pulse/photos/` — Weekly photo prompt and gallery
  - `/pulse/statistics/` — Activity statistics and Fitdays data
- Extracted the shared application shell into `src/components/PulseApp.astro` and `src/layouts/Base.astro`.
- Sidebar links navigate between routes and highlight the active page.
- Preserved the existing authentication, language toggle, theme toggle, workout logging, photos, and Fitdays GitHub Actions workflow.
- Statistics page queries the signed-in user's own rows from `body_composition_measurements` and `fitdays_body_composition_summaries`.
- Shows dated measurement history, including impedance in ohms when the importer has a real value.
- Shows Fitdays aggregate statistics separately, without assigning them to individual measurement dates.
- Importer now passes through explicitly named composition fields when returned on the dated record or matching detail response. It does not infer or synthesize missing values.

## Fitdays data caveat

The latest supplied Fitdays measurement was marked `is_weight_only: true`; its detail response returned `composition: null` and an API electrode-type mismatch error. Therefore the current impedance field is expected to display `—` until Fitdays returns an actual impedance value. This update adds end-to-end support; it cannot manufacture data the API has not supplied.

## Deploy

1. Extract this ZIP into the root of the existing repository and merge/overwrite the included files.
2. Do not replace or delete `.git` or `.env`. Neither is included in this ZIP.
3. Keep your existing GitHub Actions secrets and Fitdays schedule. The supplied `.github/workflows/fitdays-import.yml` is preserved from the uploaded baseline.
4. Locally run `npm install` and `npm run build`, then commit and push to `main`.
5. Confirm the Pages deployment has completed. Visit the five routes listed above.

No new Supabase migration is required. The existing policies on both Fitdays tables grant authenticated users access only to rows where `auth.uid() = user_id`.

## Validation performed

- JavaScript syntax check passed for the shared application script.
- Python syntax check passed for the updated Fitdays importer.
- Static checks confirmed all five routes and both Fitdays table queries are present.
- A full Astro production build could not be completed in the preparation environment because `npm install` timed out. Please rely on the repository's build/deploy result as the final build verification.
