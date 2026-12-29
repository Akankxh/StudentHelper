-- Safe to run more than once. Run in Supabase > SQL Editor.
create table if not exists public.schools (
  id bigint generated always as identity primary key,
  name text not null check (char_length(name) between 1 and 120),
  city text not null check (char_length(city) between 1 and 80),
  created_at timestamptz not null default now()
);
create unique index if not exists schools_name_city_key on public.schools (lower(name), lower(city));

create table if not exists public.assessments (
  id uuid primary key default gen_random_uuid(),
  request_id uuid unique,
  school_id bigint not null references public.schools(id),
  mode text not null check (mode in ('decided','undecided')),
  target_stream text check (target_stream in ('PCM','PCB')),
  parent_preferred_stream text check (parent_preferred_stream in ('PCM','PCB')),
  top_stream text not null check (top_stream in ('PCM','PCB')),
  runner_up_stream text not null check (runner_up_stream in ('PCM','PCB')),
  scores jsonb not null,
  watch_outs text[] not null default '{}',
  clarity_before smallint not null check (clarity_before between 1 and 5),
  clarity_after smallint check (clarity_after between 1 and 5),
  pdf_downloaded boolean not null default false,
  whatsapp_shared boolean not null default false,
  utm_campaign text check (char_length(utm_campaign) <= 80),
  created_at timestamptz not null default now()
);
create index if not exists assessments_school_idx on public.assessments (school_id);

create table if not exists public.app_opens (day date primary key, opens bigint not null default 0);

-- No policies on purpose: Supabase's public API keys get no access. Only the backend connects.
alter table public.schools enable row level security;
alter table public.assessments enable row level security;
alter table public.app_opens enable row level security;
revoke all on public.schools, public.assessments, public.app_opens from anon, authenticated;
