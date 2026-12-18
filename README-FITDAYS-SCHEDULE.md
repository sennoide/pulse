# PULSE Fitdays daily sync

This package updates the existing workflow at `.github/workflows/fitdays-import.yml`.
It keeps manual `workflow_dispatch` runs and adds a daily scheduled run at 07:00 Brazil time (10:00 UTC).

## Install
1. Extract this ZIP into the root of your PULSE repository, merging folders.
2. Commit and push the workflow change to the default branch (`main`).
3. In GitHub Actions, confirm `PULSE · Fitdays import (manual validation)` appears.
4. Run it manually once after the update, then check the Actions run history for subsequent scheduled runs.

GitHub scheduled workflows run from the default branch and may start later than the exact scheduled minute. Keep the existing repository secrets unchanged. No SQL migration is required.
