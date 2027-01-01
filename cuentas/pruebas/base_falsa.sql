-- Imita lo mínimo de Supabase para probar esquema.sql en un Postgres normal.
create role anon; create role authenticated; create role service_role bypassrls;
create schema auth;
create table auth.users (id uuid primary key, email text);
create table auth.identities (user_id uuid references auth.users(id) on delete cascade, provider text, identity_data jsonb);
create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $$;
grant usage on schema auth, public to anon, authenticated, service_role;
grant execute on function auth.uid() to anon, authenticated, service_role;
alter default privileges in schema public grant all on tables to anon, authenticated, service_role;   -- como Supabase
alter default privileges in schema public grant execute on functions to anon, authenticated, service_role;
create schema storage; grant usage on schema storage to anon, authenticated, service_role;
create table storage.buckets (id text primary key, name text, public boolean, file_size_limit bigint, allowed_mime_types text[]);
create table storage.objects (id uuid default gen_random_uuid(), bucket_id text, name text, owner_id text, created_at timestamptz default now(), unique (bucket_id, name));
alter table storage.objects enable row level security; grant select, insert, update, delete on storage.objects to authenticated, anon;   -- como Supabase: manda la política
