# PULSE website update: multi-page navigation + Fitdays

This package adds separate static routes for Overview, Journal, Exercise Library, Photo Gallery, and Trends & Data. The shared application shell preserves the existing authentication, language toggle, theme, and features.

Fitdays data is queried client-side using the signed-in user's Supabase session and the existing RLS policies:
- `body_composition_measurements`: dated records, including `impedance_ohms` (rendered in Ω when present).
- `fitdays_body_composition_summaries`: aggregate snapshots, explicitly separated from dated measurements.

Missing values are shown as em dashes, never as zero. Your current Fitdays API response only has a weight-only record, so impedance and body-composition cards will remain blank until Fitdays provides actual values. No new SQL migration is included or required.

## Build
`npm install` then `npm run build`. Deploy the contents of `dist/` to GitHub Pages as usual.
