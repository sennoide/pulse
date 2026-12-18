# PULSE — Personal Training Journal

PULSE is a static Astro 5 website for a private training journal, exercise library, progress-photo gallery, activity statistics, and Fitdays measurements. It is designed for GitHub Pages at `https://sennoide.github.io/pulse/` and uses Supabase for authentication, database records, and private photo storage.

## Included pages

- **Overview** (`/pulse/`): daily mobility, HIIT, cooldown, optional run and chess logging, weekly photo upload, and recent activity.
- **Journal** (`/pulse/journal/`): recent sessions, detailed session dialogs, and per-entry deletion.
- **Exercise library** (`/pulse/exercises/`): add and remove personal exercises by category.
- **Photo gallery** (`/pulse/photos/`): private progress-photo previews and deletion.
- **Statistics** (`/pulse/statistics/`): HIIT, running, chess, and intensity trends, plus individual Fitdays readings and separate aggregate snapshots.

The interface supports Brazilian Portuguese and English, plus dark and light themes.

## Local development

Requirements: Node.js 22 or newer and npm.

```sh
cp .env.example .env
# Fill in the Supabase project URL and public anon/publishable key.
npm install
npm run dev
```

Set these variables in `.env`:

```env
PUBLIC_SUPABASE_URL=https://YOUR_PROJECT.supabase.co
PUBLIC_SUPABASE_ANON_KEY=YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY
```

Only the Supabase public anon/publishable key belongs in this static website. **Never put a Supabase `service_role` key in `.env`, client code, or GitHub Pages build variables.** The Fitdays importer uses its service-role key only inside GitHub Actions secrets.

## Supabase setup

For a brand-new database, run `supabase/schema.sql` in the Supabase SQL Editor, then apply the migrations in `supabase/migrations/` in chronological order.

For the existing PULSE database, do not rerun the base schema over existing data. Apply only migrations that have not already been applied. The migrations cover flexible scheduling/running, chess fields and private photo permissions, Fitdays individual measurements, Fitdays aggregate summaries, staging, and service-role import grants.

The app expects:

- `exercises`, `sessions`, and `progress_photos` tables;
- a private Storage bucket named `progress-photos`;
- `body_composition_measurements` and `fitdays_body_composition_summaries` for Fitdays views.

All personal records remain protected by row-level security. Progress photos are stored in each user's own folder in a private bucket. The browser app never uses the service-role key.

## GitHub Pages deployment

The repository is configured for `https://sennoide.github.io/pulse/` in `astro.config.mjs` (`site` and `base`). The workflow `.github/workflows/deploy.yml` builds the site and deploys `dist/` to GitHub Pages on pushes to `main` and on manual dispatch.

1. Commit and push the project to the `main` branch.
2. In GitHub repository **Settings → Pages**, set the source to **GitHub Actions**.
3. Add repository Actions secrets named `PUBLIC_SUPABASE_URL` and `PUBLIC_SUPABASE_ANON_KEY`. The deployment workflow passes these into the Astro build so the browser app can connect to Supabase. These are public browser credentials protected by RLS, not service-role credentials.
4. Check the **Actions** tab and confirm the Pages workflow succeeds.

## Fitdays integration

The importer and its scheduled/manual workflow are in `integrations/fitdays/` and `.github/workflows/fitdays-import.yml`. The scheduled workflow runs daily at 15:00 UTC (12:00 in Recife) and can also be started manually from GitHub Actions. See `integrations/fitdays/README.md` for the required repository secrets and importer behavior. The web app displays only fields actually present in the imported records; it does not estimate or fabricate body-composition metrics when Fitdays does not return them.

## Build

```sh
npm install
npm run build
```

The output is generated in `dist/` for GitHub Pages.
