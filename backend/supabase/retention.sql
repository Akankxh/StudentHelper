-- Run once. Deletes results older than 12 months every night, as the privacy page promises.
create extension if not exists pg_cron;
select cron.schedule('delete-old-assessments', '30 21 * * *',
  $$delete from public.assessments where created_at < now() - interval '12 months'$$);
