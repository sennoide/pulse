# PULSE final features

- Journal entries are now buttons. Selecting one opens a workout detail dialog with mobility, HIIT split/difficulty/exhaustion, selected exercise names, cooldown, run metrics, and chess results.
- Progress gallery loads the user's `progress_photos` records and requests 1-hour signed URLs from the private `progress-photos` Storage bucket. Existing private Storage SELECT policies must allow the signed-in user's own folder.
- Trends & statistics includes summary KPIs, weekly HIIT trend curve and bars, weekly running distance bars, chess W/L totals, and weekly average HIIT difficulty bars. It uses the latest 180 session rows available to the app.

No database schema changes are required for these additions. Existing `sessions`, `exercises`, and `progress_photos` tables and the `progress-photos` bucket are used.
