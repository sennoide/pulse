# PULSE visual refresh

This update keeps the existing Astro + Supabase app structure and data model intact while refreshing the interface.

## What's changed
- Replaced the burgundy palette with a restrained midnight/navy and periwinkle-blue visual system.
- Added a light theme with a persistent theme preference (`pulse-theme` in browser local storage). Dark mode is the initial default; the toggle is in the top bar.
- Refined spacing, typography, borders, cards, form controls, navigation, and responsive layouts for a calmer, more consistent interface.
- Updated HIIT rotation to look at the most recent completed HIIT session before the selected date and choose the opposite body split. If there is no earlier HIIT history, the first suggested session is **Lower**. Existing completed sessions retain their saved split.

## Deploy
Overlay these project files onto the existing repository, preserving your `.env` and `.git` directories. Then commit and push to `main` to trigger GitHub Pages deployment.

```bash
git add .
git commit -m "Refresh PULSE design and HIIT rotation"
git push
```

The frontend continues to use only `PUBLIC_SUPABASE_URL` and `PUBLIC_SUPABASE_ANON_KEY`; do not put a Supabase service-role key in the browser.
