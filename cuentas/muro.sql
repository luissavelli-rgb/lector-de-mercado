-- 👥 Comunidad: el muro de la app. Se corre después de esquema.sql y se puede correr más de una vez.
-- Igual que el resto: nadie toca las tablas. Todo pasa por las funciones, que comprueban cuenta, permisos, bloqueos y límites.
-- Quien modera: la administración (es_admin) y los Mentores. Solo la administración borra lo ajeno, fija o saca a alguien.

insert into public.ajustes values ('muro_fotos_total', '4000') on conflict (clave) do nothing;      -- ~200 KB cada una: no pasa de 1 GB, lo gratis de Supabase
insert into public.ajustes values ('muro_app_dia', '2027-01-01') on conflict (clave) do nothing;   -- último día en que publicó la app; '9999-12-31' la pausa

create table if not exists public.muro_posts (
  id        bigint generated always as identity primary key,
  usuario   uuid not null references auth.users(id) on delete cascade,
  cuando    timestamptz not null default now(),
  tipo      text not null check (tipo in ('operacion', 'pregunta', 'comentario')),
  texto     text not null check (length(texto) between 1 and 1000),
  cuenta    text check (cuenta in ('demo', 'real')),
  resultado text check (resultado in ('gano', 'perdio', 'curso')),
  mercado   text not null default '' check (length(mercado) <= 20),
  foto      text unique check (foto ~ '^[0-9a-f-]{36}\.jpg$'),
  estado    text not null default 'visible' check (estado in ('visible', 'revision', 'oculta')),
  motivo    text not null default '',                                -- por qué está en revisión: primera, palabras, reportes, equipo
  revisado  boolean not null default false,                         -- el equipo ya la vio: los reportes no la ocultan solos otra vez
  fijado    boolean not null default false,
  avisado   boolean not null default false,
  elegida   bigint,                                                  -- la respuesta que eligió quien preguntó
  check ((tipo = 'operacion') = (cuenta is not null and resultado is not null))      -- toda operación dice si es demo o real y cómo terminó
);
-- Sin usuario = la escribió la app, una al día (publicaciones.py). enlace: la lección de Velitas que se abre desde ahí.
alter table public.muro_posts alter column usuario drop not null;
alter table public.muro_posts add column if not exists enlace text check (enlace ~ '^leccion-\d{1,2}$');
create table if not exists public.muro_respuestas (
  id       bigint generated always as identity primary key,
  post     bigint not null references public.muro_posts(id) on delete cascade,
  usuario  uuid not null references auth.users(id) on delete cascade,
  cuando   timestamptz not null default now(),
  texto    text not null check (length(texto) between 1 and 600),
  estado   text not null default 'visible' check (estado in ('visible', 'revision', 'oculta')),
  motivo   text not null default '',
  revisado boolean not null default false,
  avisado  boolean not null default false
);
create table if not exists public.muro_utiles (       -- "Me sirvió"
  usuario uuid not null references auth.users(id) on delete cascade,
  que     text not null check (que in ('post', 'respuesta')),
  cual    bigint not null,
  cuando  timestamptz not null default now(),
  primary key (usuario, que, cual)
);
create table if not exists public.muro_reportes (
  quien   uuid not null references auth.users(id) on delete cascade,
  que     text not null check (que in ('post', 'respuesta')),
  cual    bigint not null,
  motivo  text not null check (motivo in ('dinero', 'promete', 'engano', 'insulto', 'otra')),
  cuando  timestamptz not null default now(),
  abierto boolean not null default true,
  primary key (quien, que, cual)
);
create table if not exists public.muro_bloqueos (
  quien uuid not null references auth.users(id) on delete cascade,
  a     uuid not null references auth.users(id) on delete cascade,
  primary key (quien, a), check (quien <> a)
);
create table if not exists public.muro_personas (     -- aceptó las reglas, y hasta cuándo vio sus respuestas
  usuario uuid primary key references auth.users(id) on delete cascade,
  reglas  timestamptz not null default now(),
  visto   timestamptz not null default now()
);
create index if not exists muro_posts_usuario on public.muro_posts (usuario, id desc);
create index if not exists muro_respuestas_post on public.muro_respuestas (post, id);
create index if not exists muro_respuestas_usuario on public.muro_respuestas (usuario, cuando);
create index if not exists muro_utiles_cual on public.muro_utiles (que, cual);
create index if not exists muro_reportes_cual on public.muro_reportes (que, cual) where abierto;
create index if not exists muro_bloqueos_a on public.muro_bloqueos (a);
alter table public.muro_posts      enable row level security;
alter table public.muro_respuestas enable row level security;
alter table public.muro_utiles     enable row level security;
alter table public.muro_reportes   enable row level security;
alter table public.muro_bloqueos   enable row level security;
alter table public.muro_personas   enable row level security;
revoke all on public.muro_posts, public.muro_respuestas, public.muro_utiles, public.muro_reportes, public.muro_bloqueos, public.muro_personas from anon, authenticated;

-- ---------- internas ----------
create or replace function interno.es_admin(de uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from auth.identities d join public.invitados i on i.correo = lower(d.identity_data->>'email')
    where d.user_id = de and d.provider = 'google' and coalesce(d.identity_data->>'email_verified', 'false') = 'true' and i.activo and i.es_admin)
$$;

create or replace function interno.modera(de uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select interno.es_admin(de) or exists (select 1 from public.perfiles where usuario = de and mentor)
$$;

create or replace function interno.exigir_mod() returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if not interno.modera(auth.uid()) then raise exception 'solo_equipo' using errcode = '42501'; end if;
end $$;

-- No lo sacaron. A quien se le terminó la prueba sus publicaciones le siguen, sin su nombre; lo de quien fue sacado desaparece.
create or replace function interno.sigue(de uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from auth.identities d join public.invitados i on i.correo = lower(d.identity_data->>'email')
    where d.user_id = de and d.provider = 'google' and coalesce(d.identity_data->>'email_verified', 'false') = 'true' and i.activo)
$$;

-- ¿Puede yo ver esto? Lo propio siempre; lo ajeno si está visible, su autor sigue y nadie bloqueó a nadie.
create or replace function interno.muro_veo(autor uuid, estado text, yo uuid) returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce(autor = yo, false) or (estado = 'visible' and (autor is null or interno.sigue(autor))
    and not exists (select 1 from public.muro_bloqueos b where (b.quien = yo and b.a = autor) or (b.quien = autor and b.a = yo)))
$$;

-- Quién lo escribió, liviano: la foto viaja aparte (muro_caras) y solo cuando cambia.
create or replace function interno.muro_autor(de uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select case when de is null then '{"usuario": null, "app": true, "equipo": true}'::jsonb else coalesce((select jsonb_build_object('usuario', f->>'usuario', 'rango', f->'rango', 'cara', left(md5(f->>'foto'), 10), 'equipo', interno.es_admin(de))
    from interno.ficha(de) f where f is not null), '{"usuario": null}') end
$$;

create or replace function interno.muro_json(p public.muro_posts, yo uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', p.id, 'cuando', p.cuando, 'tipo', p.tipo, 'texto', p.texto, 'cuenta', p.cuenta, 'resultado', p.resultado, 'mercado', p.mercado,
    'foto', p.foto, 'enlace', p.enlace, 'estado', p.estado, 'motivo', case when p.usuario = yo then p.motivo end, 'fijado', p.fijado, 'mio', coalesce(p.usuario = yo, false), 'autor', interno.muro_autor(p.usuario),
    'utiles', (select count(*) from public.muro_utiles u where u.que = 'post' and u.cual = p.id),
    'util', exists (select 1 from public.muro_utiles u where u.que = 'post' and u.cual = p.id and u.usuario = yo),
    'respuestas', (select count(*) from public.muro_respuestas r where r.post = p.id and interno.muro_veo(r.usuario, r.estado, yo)),
    'nuevas', case when p.usuario = yo then (select count(*) from public.muro_respuestas r where r.post = p.id and r.usuario <> yo and interno.muro_veo(r.usuario, r.estado, yo)
      and r.cuando > coalesce((select visto from public.muro_personas where usuario = yo), now())) else 0 end,
    'elegida', (select jsonb_build_object('id', r.id, 'texto', r.texto) from public.muro_respuestas r where r.id = p.elegida and r.post = p.id and interno.muro_veo(r.usuario, r.estado, yo)))
$$;

create or replace function interno.muro_resp_json(r public.muro_respuestas, yo uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('id', r.id, 'post', r.post, 'cuando', r.cuando, 'texto', r.texto, 'estado', r.estado, 'motivo', case when r.usuario = yo then r.motivo end, 'mio', r.usuario = yo, 'autor', interno.muro_autor(r.usuario),
    'utiles', (select count(*) from public.muro_utiles u where u.que = 'respuesta' and u.cual = r.id),
    'util', exists (select 1 from public.muro_utiles u where u.que = 'respuesta' and u.cual = r.id and u.usuario = yo))
$$;

-- Enlaces, correos y teléfonos no entran: por ahí empiezan las estafas. Los precios (1.08345, 88.000) sí.
create or replace function interno.muro_limpio(t text) returns text
language plpgsql immutable set search_path = '' as $$
declare x text := btrim(regexp_replace(regexp_replace(coalesce(t, ''), '[ \t\r]+', ' ', 'g'), '\n{3,}', E'\n\n', 'g'));
begin
  if x ~* '(https?:|www\.|\m(wa|t)\.me|[a-z0-9-]\.(com|net|org|info|app|xyz|link|site|online|vip|club)\M|\S@\S+\.\S)'
    or x ~ '(\m3\d{2}[ .-]?\d{3}[ .-]?\d{2}[ .-]?\d{2}\M|\+\d[\d .-]{7,}\d|\m\d{8,}\M)' then raise exception 'con_contacto'; end if;
  return x;
end $$;

-- Frases de las estafas más comunes: no se prohíben, las mira el equipo antes de salir.
create or replace function interno.muro_sospechoso(t text) returns boolean
language sql immutable set search_path = '' as $$
  select t ~* '(whats?app|telegram|escr[ií]b[ea]me|h[aá]blame al|al privado|garanti[zc]|ganancias? (segura|fija|diaria)|sin riesgo|dupli(c|qu)|(manej|administr)\w*[^.\n]{0,20}(cuenta|dinero|capital|plata)|(presta|invierte|env[ií]a)\w*[^.\n]{0,20}(dinero|plata|conmigo))'
$$;

create or replace function interno.muro_exigir_reglas() returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if not exists (select 1 from public.muro_personas where usuario = auth.uid()) then raise exception 'faltan_reglas'; end if;
end $$;

-- Quién escribió un post o una respuesta que yo puedo ver (vacío si no; puros ceros si fue la app).
create or replace function interno.muro_autor_de(que_es text, cual_es bigint) returns uuid
language sql stable security definer set search_path = '' as $$
  select coalesce(p.usuario, '00000000-0000-0000-0000-000000000000') from public.muro_posts p where que_es = 'post' and p.id = cual_es and interno.muro_veo(p.usuario, p.estado, auth.uid())
  union all
  select r.usuario from public.muro_respuestas r join public.muro_posts p on p.id = r.post
  where que_es = 'respuesta' and r.id = cual_es and interno.muro_veo(r.usuario, r.estado, auth.uid()) and interno.muro_veo(p.usuario, p.estado, auth.uid())
$$;
revoke all on all functions in schema interno from public;

-- ---------- leer ----------
-- filtro: todo, operacion, pregunta, mias. de: solo lo de una persona (para su perfil). antes: el id del último que ya tengo.
create or replace function public.muro(filtro text default 'todo', antes bigint default null, de text default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare yo uuid := auth.uid(); quien uuid := case when filtro = 'mias' then auth.uid() when de is not null then interno.id_de(de) end; lista jsonb; fijos jsonb := '[]'; n int;
begin
  perform interno.exigir();
  if de is not null and quien is null then return jsonb_build_object('posts', '[]'::jsonb, 'mas', false); end if;
  select coalesce(jsonb_agg(interno.muro_json(x, yo) order by x.id desc), '[]'), count(*) into lista, n from (
    select p.* from public.muro_posts p
    where (antes is null or p.id < antes) and (quien is null or p.usuario = quien) and (filtro not in ('operacion', 'pregunta') or p.tipo = filtro)
      and (quien is not null or filtro <> 'todo' or not p.fijado) and interno.muro_veo(p.usuario, p.estado, yo)
    order by p.id desc limit 15) x;
  if antes is null and quien is null and filtro = 'todo' then
    select coalesce(jsonb_agg(interno.muro_json(p, yo) order by p.id desc), '[]') into fijos from public.muro_posts p where p.fijado and interno.muro_veo(p.usuario, p.estado, yo);
  end if;
  return jsonb_build_object('posts', fijos || lista, 'mas', n = 15);
end $$;

-- Lo mínimo al abrir la app: si acepté las reglas, mi papel y qué tengo pendiente.
create or replace function public.muro_yo() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare yo uuid := auth.uid(); mod boolean;
begin
  perform interno.exigir(); mod := interno.modera(yo);
  return jsonb_build_object('reglas', exists (select 1 from public.muro_personas where usuario = yo), 'modera', mod, 'admin', interno.es_admin(yo),
    'nuevas', (select count(*) from public.muro_respuestas r join public.muro_posts p on p.id = r.post join public.muro_personas m on m.usuario = yo
      where p.usuario = yo and r.usuario <> yo and r.cuando > m.visto and interno.muro_veo(r.usuario, r.estado, yo)),
    'por_revisar', case when mod then jsonb_array_length(interno.muro_cola(yo)) else 0 end);
end $$;

-- Lo que el equipo tiene por mirar: lo que está en revisión y lo que alguien reportó.
create or replace function interno.muro_cola(yo uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(x.j order by x.cuando), '[]') from (
    select p.cuando, jsonb_build_object('que', 'post', 'item', interno.muro_json(p, yo), 'porque', p.motivo,
      'reportes', (select coalesce(jsonb_object_agg(motivo, n), '{}') from (select motivo, count(*) n from public.muro_reportes where que = 'post' and cual = p.id and abierto group by motivo) r)) j
    from public.muro_posts p where (p.usuario is null or interno.sigue(p.usuario)) and (p.estado = 'revision' or exists (select 1 from public.muro_reportes r where r.que = 'post' and r.cual = p.id and r.abierto))
    union all
    select a.cuando, jsonb_build_object('que', 'respuesta', 'item', interno.muro_resp_json(a, yo), 'porque', a.motivo,
      'reportes', (select coalesce(jsonb_object_agg(motivo, n), '{}') from (select motivo, count(*) n from public.muro_reportes where que = 'respuesta' and cual = a.id and abierto group by motivo) r))
    from public.muro_respuestas a where interno.sigue(a.usuario) and (a.estado = 'revision' or exists (select 1 from public.muro_reportes r where r.que = 'respuesta' and r.cual = a.id and r.abierto))) x
$$;
revoke all on function interno.muro_cola(uuid) from public;

create or replace function public.muro_post(cual bigint) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare yo uuid := auth.uid(); p public.muro_posts; mod boolean;
begin
  perform interno.exigir(); mod := interno.modera(yo);
  select * into p from public.muro_posts where id = cual;
  if p.id is null or not (interno.muro_veo(p.usuario, p.estado, yo) or (mod and p.estado <> 'visible')) then return null; end if;
  return interno.muro_json(p, yo) || jsonb_build_object('lista', (select coalesce(jsonb_agg(interno.muro_resp_json(r, yo) order by (r.id is not distinct from p.elegida) desc, r.id), '[]')
    from public.muro_respuestas r where r.post = cual and interno.muro_veo(r.usuario, r.estado, yo)));
end $$;

create or replace function public.muro_caras(de text[]) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  return (select coalesce(jsonb_object_agg(u, interno.ficha(interno.id_de(u))->>'foto'), '{}') from (select distinct x u from unnest(de[1:40]) x where x is not null) y);
end $$;

create or replace function public.muro_visto() returns void
language plpgsql security definer set search_path = '' as $$
begin perform interno.exigir(); update public.muro_personas set visto = now() where usuario = auth.uid(); end $$;

-- ---------- escribir ----------
create or replace function public.muro_reglas() returns void
language plpgsql security definer set search_path = '' as $$
begin perform interno.exigir(); insert into public.muro_personas (usuario) values (auth.uid()) on conflict do nothing; end $$;

create or replace function public.muro_publicar(tipo_de text, texto_de text, cuenta_de text default null, resultado_de text default null, mercado_de text default '', foto_de text default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); t text := interno.muro_limpio(texto_de); m text := btrim(coalesce(mercado_de, '')); op boolean := tipo_de = 'operacion'; por text := ''; nuevo bigint;
begin
  perform interno.muro_exigir_reglas();
  perform pg_advisory_xact_lock(hashtext('muro' || yo::text));
  if t = '' then raise exception 'sin_texto'; end if;
  perform interno.muro_limpio(m);
  if op and (cuenta_de is null or resultado_de is null) then raise exception 'falta_cuenta'; end if;
  if (select count(*) from public.muro_posts where usuario = yo and cuando > now() - interval '1 day') >= 10 then raise exception 'demasiados'; end if;
  if foto_de is not null and not exists (select 1 from storage.objects where bucket_id = 'muro' and name = foto_de and owner_id = yo::text) then raise exception 'sin_foto'; end if;
  if not interno.modera(yo) then
    if not exists (select 1 from public.muro_posts where usuario = yo and revisado and estado = 'visible') then por := 'primera';
    elsif interno.muro_sospechoso(t || ' ' || m) then por := 'palabras'; end if;
  end if;
  insert into public.muro_posts (usuario, tipo, texto, cuenta, resultado, mercado, foto, estado, motivo)
  values (yo, tipo_de, t, case when op then cuenta_de end, case when op then resultado_de end, case when op then m else '' end, foto_de, case when por = '' then 'visible' else 'revision' end, por) returning id into nuevo;
  return jsonb_build_object('id', nuevo, 'estado', case when por = '' then 'visible' else 'revision' end, 'motivo', por);
end $$;

create or replace function public.muro_responder(en bigint, texto_de text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); t text := interno.muro_limpio(texto_de); por text := ''; nueva bigint;
begin
  perform interno.muro_exigir_reglas();
  perform pg_advisory_xact_lock(hashtext('muro' || yo::text));
  if t = '' then raise exception 'sin_texto'; end if;
  if not exists (select 1 from public.muro_posts p where p.id = en and p.estado = 'visible' and interno.muro_veo(p.usuario, p.estado, yo)) then raise exception 'no_existe'; end if;
  if (select count(*) from public.muro_respuestas where usuario = yo and cuando > now() - interval '1 day') >= 60 then raise exception 'demasiados'; end if;
  if not interno.modera(yo) and interno.muro_sospechoso(t) then por := 'palabras'; end if;
  insert into public.muro_respuestas (post, usuario, texto, estado, motivo) values (en, yo, t, case when por = '' then 'visible' else 'revision' end, por) returning id into nueva;
  return jsonb_build_object('id', nueva, 'estado', case when por = '' then 'visible' else 'revision' end);
end $$;

-- Lo propio lo borra su dueño; lo ajeno, solo la administración. La foto la borra el bot en su vuelta siguiente.
create or replace function public.muro_borrar(que_es text, cual_es bigint) returns void
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); n int; ad boolean;
begin
  perform interno.exigir(); ad := interno.es_admin(yo);
  if que_es = 'post' then
    delete from public.muro_utiles where que = 'respuesta' and cual in (select r.id from public.muro_respuestas r join public.muro_posts p on p.id = r.post where p.id = cual_es and (p.usuario = yo or ad));
    delete from public.muro_posts where id = cual_es and (usuario = yo or ad);
  else delete from public.muro_respuestas where id = cual_es and (usuario = yo or ad); end if;
  get diagnostics n = row_count;
  if n = 0 then raise exception 'no_existe'; end if;
  delete from public.muro_utiles where que = que_es and cual = cual_es;
  delete from public.muro_reportes where que = que_es and cual = cual_es;
end $$;

-- "Me sirvió". Una respuesta útil suma 5 puntos a quien ayudó, una sola vez. Para que dos amigos no se regalen puntos: máximo 3 al día de la misma persona a la misma persona.
create or replace function public.muro_util(que_es text, cual_es bigint, si boolean) returns int
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); autor uuid := interno.muro_autor_de(que_es, cual_es);
begin
  perform interno.exigir();
  if autor is null then raise exception 'no_existe'; end if;
  if autor = yo then raise exception 'es_tuya'; end if;
  if si then
    insert into public.muro_utiles (usuario, que, cual) values (yo, que_es, cual_es) on conflict do nothing;
    if que_es = 'respuesta' and (select count(*) from public.muro_utiles u join public.muro_respuestas r on r.id = u.cual
        where u.usuario = yo and u.que = 'respuesta' and r.usuario = autor and u.cuando > now() - interval '1 day') <= 3 then
      perform interno.sumar(autor, 'ayudar', 'respuesta-' || cual_es, 5);
    end if;
  else delete from public.muro_utiles where usuario = yo and que = que_es and cual = cual_es; end if;
  return (select count(*) from public.muro_utiles where que = que_es and cual = cual_es);
end $$;

create or replace function public.muro_elegir(respuesta_de bigint) returns void
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); r public.muro_respuestas;
begin
  perform interno.exigir();
  select * into r from public.muro_respuestas where id = respuesta_de and interno.muro_veo(usuario, estado, yo);
  if r.usuario = yo then raise exception 'es_tuya'; end if;
  update public.muro_posts set elegida = case when elegida is distinct from respuesta_de then respuesta_de end where id = r.post and usuario = yo and tipo = 'pregunta';
  if not found then raise exception 'no_existe'; end if;
end $$;

-- Con dos reportes de personas distintas se oculta sola, hasta que el equipo la mire. Quien reporta no se muestra a nadie.
create or replace function public.muro_reportar(que_es text, cual_es bigint, motivo_de text) returns void
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); autor uuid := interno.muro_autor_de(que_es, cual_es);
begin
  perform interno.exigir();
  if autor is null then raise exception 'no_existe'; end if;
  if autor = yo then raise exception 'es_tuya'; end if;
  if (select count(*) from public.muro_reportes where quien = yo and cuando > now() - interval '1 day') >= 20 then raise exception 'demasiados'; end if;
  insert into public.muro_reportes (quien, que, cual, motivo) values (yo, que_es, cual_es, motivo_de) on conflict do nothing;
  if que_es = 'post' then
    update public.muro_posts set avisado = false where id = cual_es;
    if (select count(*) from public.muro_reportes where que = que_es and cual = cual_es and abierto) >= 2 then
      update public.muro_posts set estado = 'revision', motivo = 'reportes' where id = cual_es and estado = 'visible' and not (revisado and motivo = 'reportes') and usuario is not null and not interno.es_admin(usuario);
    end if;
  else
    update public.muro_respuestas set avisado = false where id = cual_es;
    if (select count(*) from public.muro_reportes where que = que_es and cual = cual_es and abierto) >= 2 then
      update public.muro_respuestas set estado = 'revision', motivo = 'reportes' where id = cual_es and estado = 'visible' and not (revisado and motivo = 'reportes') and not interno.es_admin(usuario);
    end if;
  end if;
end $$;

create or replace function public.muro_bloquear(de text, si boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); otro uuid := interno.id_de(de);
begin
  perform interno.exigir();
  if otro is null or otro = yo then raise exception 'no_existe'; end if;
  if si and interno.es_admin(otro) then raise exception 'es_equipo'; end if;
  if si then insert into public.muro_bloqueos values (yo, otro) on conflict do nothing;
  else delete from public.muro_bloqueos where quien = yo and a = otro; end if;
end $$;

create or replace function public.muro_bloqueados() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  return (select coalesce(jsonb_agg(i.usuario order by i.usuario), '[]') from public.muro_bloqueos b join auth.identities d on d.user_id = b.a and d.provider = 'google'
    join public.invitados i on i.correo = lower(d.identity_data->>'email') where b.quien = auth.uid());
end $$;

-- ---------- el equipo ----------
create or replace function public.muro_revisar() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin perform interno.exigir_mod(); return interno.muro_cola(auth.uid()); end $$;

-- mostrar: sale al muro (o se queda) y cierra los reportes. ocultar: solo la ve su autor. Un Mentor no decide sobre lo suyo.
create or replace function public.muro_decidir(que_es text, cual_es bigint, accion text) returns void
language plpgsql security definer set search_path = '' as $$
declare yo uuid := auth.uid(); autor uuid;
begin
  perform interno.exigir_mod();
  if accion not in ('mostrar', 'ocultar') then raise exception 'accion_invalida'; end if;
  select coalesce(usuario, '00000000-0000-0000-0000-000000000000') into autor from public.muro_posts where que_es = 'post' and id = cual_es;
  if autor is null then select usuario into autor from public.muro_respuestas where que_es = 'respuesta' and id = cual_es; end if;
  if autor is null then raise exception 'no_existe'; end if;
  if not interno.es_admin(yo) and (autor = yo or autor = '00000000-0000-0000-0000-000000000000' or interno.es_admin(autor)) then raise exception 'solo_admin' using errcode = '42501'; end if;
  if que_es = 'post' then
    update public.muro_posts set estado = case accion when 'mostrar' then 'visible' else 'oculta' end, revisado = true,
      motivo = case when accion = 'ocultar' then 'equipo' when exists (select 1 from public.muro_reportes where que = que_es and cual = cual_es and abierto) then 'reportes' else '' end where id = cual_es;
  else
    update public.muro_respuestas set estado = case accion when 'mostrar' then 'visible' else 'oculta' end, revisado = true,
      motivo = case when accion = 'ocultar' then 'equipo' when exists (select 1 from public.muro_reportes where que = que_es and cual = cual_es and abierto) then 'reportes' else '' end where id = cual_es;
  end if;
  update public.muro_reportes set abierto = false where que = que_es and cual = cual_es;
end $$;

create or replace function public.muro_fijar(cual bigint, si boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  if si and (select count(*) from public.muro_posts where fijado) >= 2 then raise exception 'ya_hay_dos'; end if;
  update public.muro_posts set fijado = si where id = cual and estado = 'visible';
end $$;

-- Saca a alguien de la app: pierde el acceso y todo lo que publicó deja de verse.
create or replace function public.muro_sacar(de text) returns void
language plpgsql security definer set search_path = '' as $$
declare c text;
begin
  perform interno.exigir(true);
  select correo into c from public.invitados where usuario = lower(btrim(de)) and not es_admin;
  if c is null then raise exception 'no_existe'; end if;
  perform public.quitar_invitacion(c);
end $$;

-- ---------- el bot ----------
-- La publicación diaria de la app. Sin texto, solo dice si falta la de ese día. Nunca sale dos veces, aunque alguien la borre.
create or replace function public.muro_app(dia date, tipo_de text default null, texto_de text default null, enlace_de text default null) returns boolean
language plpgsql security definer set search_path = '' as $$
begin
  if texto_de is null then return exists (select 1 from public.ajustes where clave = 'muro_app_dia' and valor::date < dia); end if;
  update public.ajustes set valor = dia::text where clave = 'muro_app_dia' and valor::date < dia;
  if not found then return false; end if;
  insert into public.muro_posts (tipo, texto, enlace, revisado) values (tipo_de, texto_de, enlace_de, true);
  return true;
end $$;

create or replace function public.muro_por_avisar(marcar boolean default false) returns int
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  select count(*) into n from jsonb_array_elements(interno.muro_cola(null)) x
  where not case x->>'que' when 'post' then (select avisado from public.muro_posts where id = (x->'item'->>'id')::bigint)
    else (select avisado from public.muro_respuestas where id = (x->'item'->>'id')::bigint) end;
  if marcar then
    update public.muro_posts set avisado = true where id in (select (x->'item'->>'id')::bigint from jsonb_array_elements(interno.muro_cola(null)) x where x->>'que' = 'post');
    update public.muro_respuestas set avisado = true where id in (select (x->'item'->>'id')::bigint from jsonb_array_elements(interno.muro_cola(null)) x where x->>'que' = 'respuesta');
  end if;
  return n;
end $$;

-- Borra reportes de más de 12 meses y dice qué fotos ya no usa nadie (el archivo se borra con la API de Storage).
create or replace function public.muro_limpiar() returns jsonb
language sql security definer set search_path = '' as $$
  delete from public.muro_reportes where cuando < now() - interval '12 months';
  select coalesce(jsonb_agg(name), '[]') from (select o.name from storage.objects o where o.bucket_id = 'muro' and o.created_at < now() - interval '1 hour'
    and not exists (select 1 from public.muro_posts p where p.foto = o.name) limit 100) x;
$$;

-- ---------- fotos: cajón privado. Cada quien sube las suyas; solo las ve quien puede ver la publicación ----------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values ('muro', 'muro', false, 400000, '{image/jpeg}')
  on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

create or replace function public.muro_puedo_subir(nombre text) returns boolean
language sql stable security definer set search_path = '' as $$
  select nombre ~ '^[0-9a-f-]{36}\.jpg$' and (interno.invitacion()).correo is not null and interno.acepto()
    and exists (select 1 from public.muro_personas where usuario = auth.uid())
    and (select count(*) from storage.objects where bucket_id = 'muro' and owner_id = auth.uid()::text and created_at > now() - interval '1 day') < 15
    and (select count(*) from storage.objects where bucket_id = 'muro') < (select valor::int from public.ajustes where clave = 'muro_fotos_total')
$$;
create or replace function public.muro_veo_foto(nombre text) returns boolean
language sql stable security definer set search_path = '' as $$
  select (interno.invitacion()).correo is not null and interno.acepto() and exists (select 1 from public.muro_posts p where p.foto = nombre
    and (interno.muro_veo(p.usuario, p.estado, auth.uid()) or (interno.modera(auth.uid()) and p.estado <> 'visible')))
$$;
drop policy if exists "muro: subir" on storage.objects;
create policy "muro: subir" on storage.objects for insert to authenticated with check (bucket_id = 'muro' and public.muro_puedo_subir(name));
drop policy if exists "muro: ver" on storage.objects;
create policy "muro: ver" on storage.objects for select to authenticated using (bucket_id = 'muro' and (owner_id = auth.uid()::text or public.muro_veo_foto(name)));

do $$
declare f text;
begin
  foreach f in array array['muro(text, bigint, text)', 'muro_yo()', 'muro_post(bigint)', 'muro_caras(text[])', 'muro_visto()', 'muro_reglas()', 'muro_publicar(text, text, text, text, text, text)',
    'muro_responder(bigint, text)', 'muro_borrar(text, bigint)', 'muro_util(text, bigint, boolean)', 'muro_elegir(bigint)', 'muro_reportar(text, bigint, text)', 'muro_bloquear(text, boolean)', 'muro_bloqueados()',
    'muro_revisar()', 'muro_decidir(text, bigint, text)', 'muro_fijar(bigint, boolean)', 'muro_sacar(text)', 'muro_puedo_subir(text)', 'muro_veo_foto(text)'] loop
    execute format('revoke all on function public.%s from public, anon; grant execute on function public.%1$s to authenticated', f);
  end loop;
  foreach f in array array['muro_por_avisar(boolean)', 'muro_limpiar()', 'muro_app(date, text, text, text)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated; grant execute on function public.%1$s to service_role', f);
  end loop;
end $$;
