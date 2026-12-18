-- Allow the GitHub Actions service-role key to write Fitdays imports.
-- RLS remains enabled; service_role is never used in browser/client code.
grant all on table public.body_composition_measurements to service_role;
grant all on table public.fitdays_body_composition_summaries to service_role;
grant all on table public.fitdays_sync_staging to service_role;
