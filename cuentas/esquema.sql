-- Cuentas personales y registro de uso (Supabase / Postgres).
-- Se puede correr más de una vez. Nadie lee ni escribe las tablas directamente: todo pasa por las
-- funciones de abajo, que comprueban en cada llamada que la persona siga invitada.

create table if not exists public.ajustes (
  clave text primary key,
  valor text not null
);
insert into public.ajustes values ('version_politica', '2027-01-01'),
  ('enlace_codigo', left(replace(gen_random_uuid()::text, '-', ''), 12)), ('enlace_activo', 'si'),
  ('fotos_por_persona', '10'), ('fotos_total', '100') on conflict (clave) do nothing;   -- fotos de 📷 Análisis por día

create table if not exists public.invitados (
  correo     text primary key check (correo = lower(btrim(correo)) and correo like '%_@_%'),
  nombre     text not null default '' check (length(nombre) <= 80),
  es_admin   boolean not null default false,
  activo     boolean not null default true,
  creado     timestamptz not null default now()
);
alter table public.invitados add column if not exists usuario text unique check (usuario ~ '^[a-z0-9._]{3,20}$');
alter table public.invitados add column if not exists pendiente boolean not null default false;   -- se registró con el enlace y falta aprobarla
alter table public.invitados add column if not exists avisado   boolean not null default false;   -- ya se avisó a la persona administradora
alter table public.invitados add column if not exists telefono   text not null default '' check (telefono ~ '^(\+?[0-9]{7,15})?$');   -- solo de quien pide entrar y lo escribe
alter table public.invitados add column if not exists invito     text not null default '' check (length(invito) <= 80);              -- quién dice que le invitó
alter table public.invitados add column if not exists con_enlace boolean not null default true;                                      -- falso: pidió entrar sin el enlace vigente

create table if not exists public.consentimientos (   -- prueba de cada autorización
  usuario  uuid not null references auth.users(id) on delete cascade,
  version  text not null,
  aceptado timestamptz not null default now(),
  primary key (usuario, version)
);

create table if not exists public.eventos (
  id       bigint generated always as identity primary key,
  usuario  uuid not null references auth.users(id) on delete cascade,
  cuando   timestamptz not null default now(),
  visita   uuid not null,
  tipo     text not null check (tipo in ('entrada', 'seccion', 'senal', 'trade', 'avisos')),
  detalle  text not null default '' check (length(detalle) <= 60)
);
create index if not exists eventos_usuario_cuando on public.eventos (usuario, cuando);
create index if not exists eventos_cuando on public.eventos (cuando);

create table if not exists public.comentarios (
  id       bigint generated always as identity primary key,
  usuario  uuid not null references auth.users(id) on delete cascade,
  cuando   timestamptz not null default now(),
  pantalla text not null default '' check (length(pantalla) <= 60),
  texto    text not null check (length(btrim(texto)) between 1 and 1000)
);

create table if not exists public.datos_vivos (       -- lo que antes era público: lo escribe solo el bot
  archivo     text primary key,
  contenido   jsonb not null,
  actualizado timestamptz not null default now()
);

create table if not exists public.estado_bot (         -- memoria del bot entre vueltas; las cuentas no la leen
  archivo     text primary key,
  contenido   text not null,
  actualizado timestamptz not null default now()
);

create table if not exists public.fotos (              -- 📷 Análisis en vivo: solo cuenta cuántas; la foto no se guarda
  id       bigint generated always as identity primary key,
  usuario  uuid not null references auth.users(id) on delete cascade,
  cuando   timestamptz not null default now()
);
create index if not exists fotos_cuando on public.fotos (cuando);

alter table public.ajustes         enable row level security;
alter table public.invitados       enable row level security;
alter table public.consentimientos enable row level security;
alter table public.eventos         enable row level security;
alter table public.comentarios     enable row level security;
alter table public.datos_vivos     enable row level security;
alter table public.estado_bot      enable row level security;
alter table public.fotos           enable row level security;
revoke all on public.ajustes, public.invitados, public.consentimientos, public.eventos,
              public.comentarios, public.datos_vivos, public.estado_bot, public.fotos from anon, authenticated;
grant select, insert, update on public.datos_vivos, public.estado_bot to service_role;

-- Funciones internas (esquema aparte, que la API no publica)
create schema if not exists interno;
revoke all on schema interno from public;

-- El correo solo cuenta si lo confirmó Google: así nadie entra registrándose con el correo de otra persona.
create or replace function interno.invitacion() returns public.invitados
language sql stable security definer set search_path = '' as $$
  select i.* from public.invitados i
  where i.activo and exists (
    select 1 from auth.identities d
    where d.user_id = auth.uid() and d.provider = 'google'
      and lower(d.identity_data->>'email') = i.correo
      and coalesce(d.identity_data->>'email_verified', 'false') = 'true')
  limit 1
$$;

-- Correo confirmado por Google de quien llama (vacío si no hay).
create or replace function interno.correo_google() returns text
language sql stable security definer set search_path = '' as $$
  select lower(d.identity_data->>'email') from auth.identities d
  where d.user_id = auth.uid() and d.provider = 'google' and coalesce(d.identity_data->>'email_verified', 'false') = 'true'
  limit 1
$$;

create or replace function interno.enlace_sirve(codigo text) returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.ajustes where clave = 'enlace_activo' and valor = 'si')
     and exists (select 1 from public.ajustes where clave = 'enlace_codigo' and valor = codigo)
$$;

create or replace function interno.acepto() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.consentimientos c
    where c.usuario = auth.uid()
      and c.version = (select valor from public.ajustes where clave = 'version_politica'))
$$;

create or replace function interno.exigir(admin boolean default false) returns void
language plpgsql stable security definer set search_path = '' as $$
declare i public.invitados;
begin
  i := interno.invitacion();
  if i.correo is null then raise exception 'sin_invitacion' using errcode = '42501'; end if;
  if not interno.acepto() then raise exception 'falta_permiso' using errcode = '42501'; end if;
  if admin and not i.es_admin then raise exception 'solo_admin' using errcode = '42501'; end if;
end $$;
revoke all on all functions in schema interno from public;

-- ---------- lo que usa la app ----------
create or replace function public.mi_cuenta() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare i public.invitados; p public.invitados;
begin
  if auth.uid() is null then return jsonb_build_object('invitado', false); end if;
  i := interno.invitacion();
  select * into p from public.invitados where correo = interno.correo_google() and not activo;      -- en espera, o sin acceso
  return jsonb_build_object('invitado', i.correo is not null, 'nombre', coalesce(i.nombre, p.nombre, ''),
    'usuario', coalesce(i.usuario, p.usuario), 'pendiente', coalesce(p.pendiente, false), 'fuera', p.correo is not null and not p.pendiente,
    'abierto', exists (select 1 from public.ajustes where clave = 'enlace_activo' and valor = 'si'),
    'por_aprobar', case when i.es_admin then (select count(*) from public.invitados where pendiente) end, 'es_admin', coalesce(i.es_admin, false), 'acepto', interno.acepto(),
    'version', (select valor from public.ajustes where clave = 'version_politica'));
end $$;

create or replace function public.aceptar_politica(version_leida text, mayor_de_edad boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if (interno.invitacion()).correo is null then raise exception 'sin_invitacion' using errcode = '42501'; end if;
  if mayor_de_edad is not true then raise exception 'mayor_de_edad'; end if;
  if version_leida is distinct from (select valor from public.ajustes where clave = 'version_politica') then
    raise exception 'version_vieja';
  end if;
  insert into public.consentimientos (usuario, version) values (auth.uid(), version_leida) on conflict do nothing;
end $$;

-- ¿Esta persona puede registrarse con este enlace? A quien se le quitó el acceso, el enlace no se lo devuelve.
create or replace function public.puedo_registrarme(codigo text) returns boolean
language sql stable security definer set search_path = '' as $$
  select interno.correo_google() is not null and interno.enlace_sirve(codigo)
    and not exists (select 1 from public.invitados where correo = interno.correo_google())
$$;

-- Con el enlace deja una solicitud por aprobar; a alguien ya invitado le completa la cuenta. Usuario y permiso van juntos.
create or replace function public.registrarme(codigo text, usuario_nuevo text, version_leida text, mayor_de_edad boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare u text := lower(btrim(usuario_nuevo)); c text := interno.correo_google();
begin
  if mayor_de_edad is not true then raise exception 'mayor_de_edad'; end if;
  if version_leida is distinct from (select valor from public.ajustes where clave = 'version_politica') then
    raise exception 'version_vieja';
  end if;
  if u is null or u !~ '^[a-z0-9._]{3,20}$' then raise exception 'usuario_invalido'; end if;
  if (interno.invitacion()).correo is null then
    if not public.puedo_registrarme(codigo) then raise exception 'sin_invitacion' using errcode = '42501'; end if;
    insert into public.invitados (correo, activo, pendiente, nombre)
    select c, false, true, left(btrim(coalesce(d.identity_data->>'full_name', d.identity_data->>'name', '')), 80)
    from auth.identities d where d.user_id = auth.uid() and d.provider = 'google' limit 1;
  end if;
  begin update public.invitados set usuario = u where correo = c;
  exception when unique_violation then raise exception 'usuario_ocupado'; end;
  insert into public.consentimientos (usuario, version) values (auth.uid(), version_leida) on conflict do nothing;
end $$;

-- Solicitud de alguien nuevo, con los datos que lee quien aprueba. El enlace vigente no es obligatorio (se anota si lo traía), pero apagarlo cierra las solicitudes.
create or replace function public.solicitar(codigo text, usuario_nuevo text, nombre_nuevo text, quien_invito text, telefono_nuevo text,
  version_leida text, mayor_de_edad boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare u text := lower(btrim(usuario_nuevo)); c text := interno.correo_google(); trae boolean := coalesce(interno.enlace_sirve(codigo), false);
begin
  if mayor_de_edad is not true then raise exception 'mayor_de_edad'; end if;
  if version_leida is distinct from (select valor from public.ajustes where clave = 'version_politica') then raise exception 'version_vieja'; end if;
  if c is null or exists (select 1 from public.invitados where correo = c)
     or not exists (select 1 from public.ajustes where clave = 'enlace_activo' and valor = 'si') then
    raise exception 'sin_invitacion' using errcode = '42501';
  end if;
  if u is null or u !~ '^[a-z0-9._]{3,20}$' then raise exception 'usuario_invalido'; end if;
  if length(btrim(coalesce(nombre_nuevo, ''))) not between 3 and 80 or length(btrim(coalesce(quien_invito, ''))) not between 2 and 80 then
    raise exception 'faltan_datos';
  end if;
  if not trae and (select count(*) from public.invitados where pendiente and not con_enlace) >= 30 then raise exception 'muchas_solicitudes'; end if;
  if exists (select 1 from public.invitados where usuario = u) then raise exception 'usuario_ocupado'; end if;
  insert into public.invitados (correo, activo, pendiente, nombre, usuario, telefono, invito, con_enlace)
  values (c, false, true, btrim(nombre_nuevo), u, coalesce(telefono_nuevo, ''), btrim(quien_invito), trae);
  insert into public.consentimientos (usuario, version) values (auth.uid(), version_leida) on conflict do nothing;
end $$;

-- Si nada cambió desde "ya_tengo", no repite el contenido: ahorra la descarga gratis del mes.
create or replace function public.leer_datos(nombre_archivo text, ya_tengo timestamptz default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  return (select jsonb_build_object('actualizado', actualizado,
      'contenido', case when actualizado is distinct from ya_tengo then contenido end)
    from public.datos_vivos where archivo = nombre_archivo);
end $$;

create or replace function public.registrar_uso(lista jsonb) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if jsonb_typeof(lista) <> 'array' or jsonb_array_length(lista) > 50 then raise exception 'lista_invalida'; end if;
  if (select count(*) from public.eventos where usuario = auth.uid() and cuando > now() - interval '1 day') > 2000 then
    return;                                            -- tope por persona, para que nadie llene la base
  end if;
  insert into public.eventos (usuario, visita, tipo, detalle)
  select auth.uid(), (e->>'visita')::uuid, e->>'tipo', left(coalesce(e->>'detalle', ''), 60)
  from jsonb_array_elements(lista) with ordinality as x(e, n) order by n;
end $$;

create or replace function public.enviar_comentario(texto_comentario text, en_pantalla text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if (select count(*) from public.comentarios where usuario = auth.uid() and cuando > now() - interval '1 day') >= 20 then
    raise exception 'demasiados';
  end if;
  insert into public.comentarios (usuario, texto, pantalla)
  values (auth.uid(), btrim(texto_comentario), left(coalesce(en_pantalla, ''), 60));
end $$;

-- Borra la cuenta, su uso, sus comentarios y su invitación. No exige invitación activa: es su derecho.
create or replace function public.borrar_mi_cuenta() returns void
language plpgsql security definer set search_path = '' as $$
declare i public.invitados;
begin
  if auth.uid() is null then raise exception 'sin_sesion' using errcode = '42501'; end if;
  i := interno.invitacion();
  if i.es_admin and (select count(*) from public.invitados where es_admin and activo) = 1 then
    raise exception 'ultimo_admin';
  end if;
  delete from public.invitados where correo in (
    select lower(d.identity_data->>'email') from auth.identities d
    where d.user_id = auth.uid() and d.provider = 'google');
  delete from auth.users where id = auth.uid();
end $$;

-- ---------- solo la persona administradora ----------
create or replace function public.invitar(correo_nuevo text, nombre_nuevo text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  insert into public.invitados (correo, nombre) values (lower(btrim(correo_nuevo)), left(btrim(coalesce(nombre_nuevo, '')), 80))
  on conflict (correo) do update set activo = true, pendiente = false,
    nombre = case when excluded.nombre = '' then public.invitados.nombre else excluded.nombre end;
end $$;

-- Enlace para que la gente se registre sola. accion: ver, cambiar (el anterior deja de servir), encender, apagar.
create or replace function public.enlace(accion text default 'ver') returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  if accion = 'cambiar' then
    update public.ajustes set valor = left(replace(gen_random_uuid()::text, '-', ''), 12) where clave = 'enlace_codigo';
  elsif accion in ('encender', 'apagar') then
    update public.ajustes set valor = case accion when 'encender' then 'si' else 'no' end where clave = 'enlace_activo';
  elsif accion <> 'ver' then raise exception 'accion_invalida'; end if;
  return jsonb_build_object('codigo', (select valor from public.ajustes where clave = 'enlace_codigo'),
    'activo', (select valor = 'si' from public.ajustes where clave = 'enlace_activo'));
end $$;

create or replace function public.quitar_invitacion(correo_fuera text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  if lower(btrim(correo_fuera)) = (interno.invitacion()).correo then raise exception 'eres_tu'; end if;
  update public.invitados set activo = false, pendiente = false, telefono = '', invito = '' where correo = lower(btrim(correo_fuera));
end $$;

-- La política promete no guardar el uso más de 12 meses: el bot llama a esto en cada vuelta.
create or replace function public.borrar_viejo() returns void
language sql security definer set search_path = '' as $$
  delete from public.eventos where cuando < now() - interval '12 months';
  delete from public.comentarios where cuando < now() - interval '12 months';
  delete from public.fotos where cuando < now() - interval '12 months';
$$;

-- 📷 La función leer-foto la llama con la sesión de la persona antes de gastar en la IA: comprueba la cuenta y el límite del día (Bogotá).
create or replace function public.pedir_foto() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare hoy timestamptz := date_trunc('day', now() at time zone 'America/Bogota') at time zone 'America/Bogota';
  tope int := (select valor::int from public.ajustes where clave = 'fotos_por_persona'); mias int; nueva bigint;
begin
  perform interno.exigir();
  perform pg_advisory_xact_lock(hashtext('pedir_foto'));      -- dos fotos a la vez no se saltan el límite
  select count(*) into mias from public.fotos where usuario = auth.uid() and cuando >= hoy;
  if mias >= tope then raise exception 'limite_persona'; end if;
  if (select count(*) from public.fotos where cuando >= hoy) >= (select valor::int from public.ajustes where clave = 'fotos_total') then
    raise exception 'limite_total';
  end if;
  insert into public.fotos (usuario) values (auth.uid()) returning id into nueva;
  return jsonb_build_object('id', nueva, 'quedan', tope - mias - 1);
end $$;

-- Si la IA no respondió, la foto no cuenta. Solo la llama la función, nunca la app.
create or replace function public.devolver_foto(foto bigint) returns void
language sql security definer set search_path = '' as $$ delete from public.fotos where id = foto $$;
revoke all on function public.pedir_foto() from public, anon;
grant execute on function public.pedir_foto() to authenticated;
revoke all on function public.devolver_foto(bigint) from public, anon, authenticated;
grant execute on function public.devolver_foto(bigint) to service_role;

-- El bot pregunta cuántas solicitudes faltan por avisar y, si el aviso salió, las marca.
create or replace function public.solicitudes_nuevas(marcar boolean default false) returns int
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  select count(*) into n from public.invitados where pendiente and not avisado;
  if marcar then update public.invitados set avisado = true where pendiente and not avisado; end if;
  return n;
end $$;

-- Lo mismo, con el nombre y quién invitó para que el aviso diga de quién se trata. Se marcan por correo, así no se pierde una que llegue en medio.
create or replace function public.solicitudes_por_avisar(marcar text[] default null) returns jsonb
language plpgsql security definer set search_path = '' as $$
begin
  if marcar is not null then update public.invitados set avisado = true where correo = any(marcar); end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('correo', correo, 'nombre', nombre, 'invito', invito) order by creado), '[]')
    from public.invitados where pendiente and not avisado);
end $$;

-- Resumen para la página privada.
create or replace function public.resumen_uso(dias int default 30) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare desde timestamptz := now() - make_interval(days => least(greatest(dias, 1), 365)); r jsonb;
begin
  perform interno.exigir(true);
  with u as (
    select distinct on (i.correo) i.correo, i.nombre, i.usuario, i.activo, i.pendiente, i.creado, i.es_admin, i.telefono, i.invito, i.con_enlace, d.user_id
    from public.invitados i
    left join auth.identities d on d.provider = 'google' and lower(d.identity_data->>'email') = i.correo
    order by i.correo
  ), ev as (
    select e.*, (e.cuando at time zone 'America/Bogota')::date as dia from public.eventos e
    where e.cuando >= desde and e.usuario in (select user_id from u where not es_admin)   -- tu propio uso no cuenta
  ), ultimas as (
    select distinct on (visita) visita, detalle from ev where tipo = 'seccion' order by visita, id desc
  )
  select jsonb_build_object(
    'personas', (select coalesce(jsonb_agg(jsonb_build_object('correo', u.correo, 'nombre', u.nombre, 'usuario', u.usuario, 'activo', u.activo, 'pendiente', u.pendiente, 'pidio', u.creado, 'telefono', u.telefono, 'invito', u.invito, 'con_enlace', u.con_enlace,
        'es_admin', u.es_admin, 'entro', u.user_id is not null,
        'ultima', (select max(cuando) from public.eventos e where e.usuario = u.user_id),
        'dias', (select count(distinct dia) from ev where ev.usuario = u.user_id),
        'visitas', (select count(distinct visita) from ev where ev.usuario = u.user_id),
        'senales', (select count(*) from ev where ev.usuario = u.user_id and tipo = 'senal'),
        'trades', (select count(*) from ev where ev.usuario = u.user_id and tipo = 'trade')) order by u.nombre, u.correo), '[]') from u),
    'activos', (select count(distinct usuario) from ev),
    'vuelven', (select count(*) from (select usuario from ev group by usuario having count(distinct dia) >= 2) x),
    'visitas', (select count(distinct visita) from ev),
    'secciones', (select coalesce(jsonb_agg(jsonb_build_object('nombre', detalle, 'personas', p, 'veces', n) order by p desc, n desc, detalle), '[]')
        from (select detalle, count(distinct usuario) p, count(*) n from ev where tipo = 'seccion' group by detalle) x),
    'salidas', (select coalesce(jsonb_agg(jsonb_build_object('nombre', detalle, 'veces', n) order by n desc, detalle), '[]')
        from (select detalle, count(*) n from ultimas group by detalle) x),
    'comentarios', (select coalesce(jsonb_agg(jsonb_build_object('nombre', coalesce(x.usuario_nombre, nullif(x.nombre, ''), x.correo, '—'), 'cuando', x.cuando,
        'pantalla', x.pantalla, 'texto', x.texto) order by x.cuando desc), '[]')
        from (select c.*, u.usuario as usuario_nombre, u.nombre, u.correo from public.comentarios c left join u on u.user_id = c.usuario
              where c.cuando >= desde order by c.cuando desc limit 100) x)
  ) into r;
  return r;
end $$;

revoke all on function public.mi_cuenta(), public.aceptar_politica(text, boolean), public.leer_datos(text, timestamptz),
  public.registrar_uso(jsonb), public.enviar_comentario(text, text), public.borrar_mi_cuenta(),
  public.invitar(text, text), public.quitar_invitacion(text), public.resumen_uso(int),
  public.puedo_registrarme(text), public.registrarme(text, text, text, boolean), public.enlace(text), public.solicitar(text, text, text, text, text, text, boolean) from public, anon;
grant execute on function public.mi_cuenta(), public.aceptar_politica(text, boolean), public.leer_datos(text, timestamptz),
  public.registrar_uso(jsonb), public.enviar_comentario(text, text), public.borrar_mi_cuenta(),
  public.invitar(text, text), public.quitar_invitacion(text), public.resumen_uso(int),
  public.puedo_registrarme(text), public.registrarme(text, text, text, boolean), public.enlace(text), public.solicitar(text, text, text, text, text, text, boolean) to authenticated;
revoke all on function public.borrar_viejo(), public.solicitudes_nuevas(boolean), public.solicitudes_por_avisar(text[]) from public, anon, authenticated;
grant execute on function public.borrar_viejo(), public.solicitudes_nuevas(boolean), public.solicitudes_por_avisar(text[]) to service_role;
