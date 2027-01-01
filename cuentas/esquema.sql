-- Cuentas personales y registro de uso (Supabase / Postgres).
-- Se puede correr más de una vez. Nadie lee ni escribe las tablas directamente: todo pasa por las
-- funciones de abajo, que comprueban en cada llamada que la persona siga invitada.

create table if not exists public.ajustes (
  clave text primary key,
  valor text not null
);
insert into public.ajustes values ('version_politica', '2027-01-03'),
  ('enlace_codigo', left(replace(gen_random_uuid()::text, '-', ''), 12)), ('enlace_activo', 'si'),
  ('fotos_por_persona', '10'), ('fotos_total', '100'), ('fotos_en_prueba', '3'),   -- fotos de 📷 Análisis por día
  ('prueba_dias', '7'), ('prueba_entrada', 'aprobar'),   -- quién empieza la prueba gratis sin esperar: 'enlace' (el de la administración), 'enlaces' (ese o el de un miembro), 'todos' o 'aprobar' (nadie)
  ('sal', gen_random_uuid()::text) on conflict (clave) do nothing;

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
alter table public.invitados add column if not exists prueba_hasta timestamptz;                       -- fin de la prueba gratis; vacío = acceso sin límite
alter table public.invitados add column if not exists sigue       timestamptz;                        -- tocó "Quiero seguir" al terminar la prueba
alter table public.invitados add column if not exists sigue_avisado boolean not null default false;
alter table public.invitados add column if not exists codigo_ref  text unique default substr(md5(gen_random_uuid()::text), 1, 7);   -- su código para invitar
alter table public.invitados add column if not exists referido_por text references public.invitados(correo) on delete set null;       -- el miembro que la trajo
alter table public.invitados add column if not exists enlace_apagado boolean not null default false;                                 -- la administración apagó su enlace
create index if not exists invitados_referido on public.invitados (referido_por);

create table if not exists public.pruebas_usadas (    -- para que borrar la cuenta no regale otra prueba: una huella, no el correo
  huella text primary key,
  hasta  timestamptz not null
);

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
alter table public.pruebas_usadas  enable row level security;
revoke all on public.ajustes, public.invitados, public.consentimientos, public.eventos,
              public.comentarios, public.datos_vivos, public.estado_bot, public.fotos, public.pruebas_usadas from anon, authenticated;
grant select, insert, update on public.datos_vivos, public.estado_bot to service_role;

-- Funciones internas (esquema aparte, que la API no publica)
create schema if not exists interno;
revoke all on schema interno from public;

-- El correo solo cuenta si lo confirmó Google: así nadie entra registrándose con el correo de otra persona.
create or replace function interno.invitacion() returns public.invitados
language sql stable security definer set search_path = '' as $$
  select i.* from public.invitados i
  where i.activo and (i.prueba_hasta is null or i.prueba_hasta > now()) and exists (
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

create or replace function interno.huella(correo text) returns text
language sql stable security definer set search_path = '' as $$
  select encode(sha256(convert_to((select valor from public.ajustes where clave = 'sal') || lower(btrim(correo)), 'UTF8')), 'hex')
$$;

-- Hasta cuándo va la prueba de este correo: la que ya había usado, o una nueva desde hoy.
create or replace function interno.fin_prueba(correo text) returns timestamptz
language sql stable security definer set search_path = '' as $$
  select coalesce((select hasta from public.pruebas_usadas where huella = interno.huella(correo)),
    now() + make_interval(days => (select valor::int from public.ajustes where clave = 'prueba_dias')))
$$;

-- El miembro con acceso que tiene este código o este nombre de usuario.
create or replace function interno.miembro(quien text) returns public.invitados
language sql stable security definer set search_path = '' as $$
  select i.* from public.invitados i
  where i.activo and (i.codigo_ref = lower(btrim(quien)) or i.usuario = lower(ltrim(btrim(quien), '@')))
  order by (i.codigo_ref = lower(btrim(quien))) desc limit 1
$$;

-- El miembro dueño de este enlace, si el enlace sirve hoy: con acceso vigente y sin apagar. Solo por código, nunca por nombre de usuario.
create or replace function interno.dueno_enlace(codigo_de text) returns public.invitados
language sql stable security definer set search_path = '' as $$
  select i.* from public.invitados i
  where i.activo and not i.enlace_apagado and i.codigo_ref = lower(btrim(codigo_de)) and (i.prueba_hasta is null or i.prueba_hasta > now())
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
  select * into p from public.invitados where correo = interno.correo_google();
  return jsonb_build_object('invitado', i.correo is not null, 'nombre', coalesce(i.nombre, p.nombre, ''),
    'usuario', coalesce(i.usuario, p.usuario), 'pendiente', coalesce(p.pendiente, false), 'fuera', p.correo is not null and not p.activo and not p.pendiente,
    'prueba_hasta', p.prueba_hasta, 'terminada', coalesce(p.activo and p.prueba_hasta <= now(), false), 'sigue', p.sigue is not null,
    'prueba_entrada', (select valor from public.ajustes where clave = 'prueba_entrada'),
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

-- Solicitud de alguien nuevo, con los datos que lee quien aprueba. Según 'prueba_entrada', entra de una vez en su prueba gratis o queda en espera. El enlace vigente no es obligatorio (se anota si lo traía), pero apagarlo cierra las solicitudes.
drop function if exists public.solicitar(text, text, text, text, text, text, boolean);      -- la de antes, sin referido: dos versiones confunden a la API
create or replace function public.solicitar(codigo text, usuario_nuevo text, nombre_nuevo text, quien_invito text, telefono_nuevo text,
  version_leida text, mayor_de_edad boolean, referido text default null) returns void
language plpgsql security definer set search_path = '' as $$
declare u text := lower(btrim(usuario_nuevo)); c text := interno.correo_google(); trae boolean := coalesce(interno.enlace_sirve(codigo), false); entra boolean;
  por_enlace public.invitados := interno.dueno_enlace(referido); m public.invitados;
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
  if not trae and por_enlace.correo is null and (select count(*) from public.invitados where pendiente and not con_enlace) >= 30 then raise exception 'muchas_solicitudes'; end if;
  if exists (select 1 from public.invitados where usuario = u) then raise exception 'usuario_ocupado'; end if;
  entra := case (select valor from public.ajustes where clave = 'prueba_entrada') when 'todos' then true when 'enlace' then trae when 'enlaces' then trae or por_enlace.correo is not null else false end;
  m := case when por_enlace.correo is not null then por_enlace else interno.miembro(quien_invito) end;
  insert into public.invitados (correo, activo, pendiente, nombre, usuario, telefono, invito, con_enlace, prueba_hasta, referido_por)
  values (c, entra, not entra, btrim(nombre_nuevo), u, coalesce(telefono_nuevo, ''), btrim(quien_invito), trae or por_enlace.correo is not null, case when entra then interno.fin_prueba(c) end, m.correo);
  insert into public.consentimientos (usuario, version) values (auth.uid(), version_leida) on conflict do nothing;
end $$;

-- Quién invita con este código: solo su nombre de usuario, para mostrarlo en el registro.
create or replace function public.quien_invita(codigo_de text) returns text
language sql stable security definer set search_path = '' as $$
  select (interno.dueno_enlace(codigo_de)).usuario where interno.correo_google() is not null
$$;

-- Mi código para invitar y cuántas personas entraron con él. Sin nombres: eso solo lo ve quien administra.
create or replace function public.mis_referidos() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare yo public.invitados;
begin
  perform interno.exigir();
  yo := interno.invitacion();
  return jsonb_build_object('codigo', yo.codigo_ref, 'apagado', yo.enlace_apagado,
    'pidieron', (select count(*) from public.invitados where referido_por = yo.correo),
    'activas', (select count(*) from public.invitados where referido_por = yo.correo and activo and (prueba_hasta is null or prueba_hasta > now())));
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
  perform interno.sumar(auth.uid(), 'constancia', interno.dia(now()), 2);      -- día activo, una vez al día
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
  insert into public.pruebas_usadas (huella, hasta)
    select interno.huella(correo), prueba_hasta from public.invitados where correo = interno.correo_google() and prueba_hasta is not null
    on conflict (huella) do update set hasta = excluded.hasta;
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
  on conflict (correo) do update set activo = true, pendiente = false, prueba_hasta = null, sigue = null,
    nombre = case when excluded.nombre = '' then public.invitados.nombre else excluded.nombre end;
end $$;

-- La administración apaga o enciende el enlace de un miembro. Quienes ya entraron con él siguen igual.
create or replace function public.enlace_de(correo_de text, apagar boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  update public.invitados set enlace_apagado = apagar where correo = lower(btrim(correo_de));
  if not found then raise exception 'no_existe'; end if;
end $$;

-- Acceso con fecha de fin (días desde hoy, o desde el fin de la prueba si aún corre), o sin límite si no se dicen días.
create or replace function public.dar_acceso(correo_de text, dias int default null) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  if dias is not null and dias not between 1 and 366 then raise exception 'dias_invalidos'; end if;
  if lower(btrim(correo_de)) = (interno.invitacion()).correo then raise exception 'eres_tu'; end if;
  update public.invitados set activo = true, pendiente = false, avisado = true, sigue = null, sigue_avisado = false,
    prueba_hasta = case when dias is not null then greatest(coalesce(prueba_hasta, now()), now()) + make_interval(days => dias) end
  where correo = lower(btrim(correo_de));
  if not found then raise exception 'no_existe'; end if;
end $$;

-- Al terminar la prueba: la persona dice que quiere seguir. No cobra nada; le avisa a quien administra.
create or replace function public.quiero_seguir() returns void
language plpgsql security definer set search_path = '' as $$
begin
  update public.invitados set sigue = now() where correo = interno.correo_google() and activo and prueba_hasta <= now() and sigue is null;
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
  delete from public.pruebas_usadas where hasta < now() - interval '12 months';
$$;

-- 📷 La función leer-foto la llama con la sesión de la persona antes de gastar en la IA: comprueba la cuenta y el límite del día (Bogotá).
create or replace function public.pedir_foto() returns jsonb
language plpgsql security definer set search_path = '' as $$
declare hoy timestamptz := date_trunc('day', now() at time zone 'America/Bogota') at time zone 'America/Bogota';
  tope int := (select valor::int from public.ajustes where clave = 'fotos_por_persona'); mias int; nueva bigint;
begin
  perform interno.exigir();
  if (interno.invitacion()).prueba_hasta is not null then
    tope := least(tope, (select valor::int from public.ajustes where clave = 'fotos_en_prueba'));
  end if;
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
  if marcar is not null then update public.invitados set avisado = true, sigue_avisado = sigue is not null where correo = any(marcar); end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('correo', correo, 'nombre', nombre, 'invito', invito,
      'tipo', case when sigue is not null then 'sigue' when pendiente then 'pide' else 'prueba' end) order by creado), '[]')
    from public.invitados where (not avisado and (pendiente or (activo and prueba_hasta is not null))) or (sigue is not null and not sigue_avisado));
end $$;

-- Resumen para la página privada.
create or replace function public.resumen_uso(dias int default 30) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare desde timestamptz := now() - make_interval(days => least(greatest(dias, 1), 365)); r jsonb;
begin
  perform interno.exigir(true);
  with u as (
    select distinct on (i.correo) i.correo, i.nombre, i.usuario, i.activo, i.pendiente, i.creado, i.es_admin, i.telefono, i.invito, i.con_enlace, i.prueba_hasta, i.sigue, i.referido_por, i.enlace_apagado, d.user_id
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
    'personas', (select coalesce(jsonb_agg(jsonb_build_object('correo', u.correo, 'nombre', u.nombre, 'usuario', u.usuario, 'activo', u.activo, 'pendiente', u.pendiente, 'pidio', u.creado, 'telefono', u.telefono, 'invito', u.invito, 'con_enlace', u.con_enlace, 'prueba_hasta', u.prueba_hasta, 'sigue', u.sigue,
        'referido_por', (select coalesce(m.usuario, nullif(m.nombre, ''), m.correo) from public.invitados m where m.correo = u.referido_por),
        'enlace_apagado', u.enlace_apagado,
        'trajo', (select count(*) from public.invitados x where x.referido_por = u.correo),
        'trajo_activas', (select count(*) from public.invitados x where x.referido_por = u.correo and x.activo and (x.prueba_hasta is null or x.prueba_hasta > now())),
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
  public.puedo_registrarme(text), public.registrarme(text, text, text, boolean), public.enlace(text), public.solicitar(text, text, text, text, text, text, boolean, text), public.quien_invita(text), public.mis_referidos(), public.dar_acceso(text, int), public.enlace_de(text, boolean), public.quiero_seguir() from public, anon;
grant execute on function public.mi_cuenta(), public.aceptar_politica(text, boolean), public.leer_datos(text, timestamptz),
  public.registrar_uso(jsonb), public.enviar_comentario(text, text), public.borrar_mi_cuenta(),
  public.invitar(text, text), public.quitar_invitacion(text), public.resumen_uso(int),
  public.puedo_registrarme(text), public.registrarme(text, text, text, boolean), public.enlace(text), public.solicitar(text, text, text, text, text, text, boolean, text), public.quien_invita(text), public.mis_referidos(), public.dar_acceso(text, int), public.enlace_de(text, boolean), public.quiero_seguir() to authenticated;
revoke all on function public.borrar_viejo(), public.solicitudes_nuevas(boolean), public.solicitudes_por_avisar(text[]) from public, anon, authenticated;
grant execute on function public.borrar_viejo(), public.solicitudes_nuevas(boolean), public.solicitudes_por_avisar(text[]) to service_role;

-- ---------- perfiles, niveles y registro de práctica ----------
-- Los puntos salen de aprender, practicar en demo y ayudar. Nunca de ganar: una práctica perdida suma lo mismo que una ganada.
create table if not exists public.perfiles (
  usuario     uuid primary key references auth.users(id) on delete cascade,
  frase       text not null default '' check (length(frase) <= 150),                 -- la biografía
  foto        text check (length(foto) <= 60000 and foto ~ '^data:image/jpeg;base64,[A-Za-z0-9+/]+=*$'),   -- cuadrada de 256 px; la reduce la app
  foto_cambio timestamptz,
  color       int  not null default 0 check (color between 0 and 5),                -- portada
  usuario_cambio timestamptz,
  mentor      boolean not null default false         -- lo elige quien administra, entre quienes ya son Guía
);
create table if not exists public.puntos (
  usuario uuid not null references auth.users(id) on delete cascade,
  motivo  text not null check (motivo in ('aprender', 'demo', 'constancia', 'ayudar')),
  clave   text not null check (length(clave) between 1 and 60),       -- lo que ya sumó no suma dos veces
  puntos  int  not null check (puntos between 1 and 50),
  cuando  timestamptz not null default now(),
  primary key (usuario, motivo, clave)
);
create table if not exists public.practicas (          -- solo la ve su dueño
  id        bigint generated always as identity primary key,
  usuario   uuid not null references auth.users(id) on delete cascade,
  cuando    timestamptz not null default now(),
  mercado   text not null check (length(btrim(mercado)) between 2 and 20),
  resultado text not null check (resultado in ('gano', 'perdio', 'espere')),
  nota      text not null default '' check (length(nota) <= 300)
);
create table if not exists public.rangos (             -- nombres, requisitos y beneficios se cambian aquí, sin publicar la app
  orden     int primary key,
  icono     text not null,
  nombre    text not null,
  pide      jsonb not null default '{}',    -- claves de interno.avance(): lecciones, dias_demo, dias_activos, anotaciones, ayudas, elegido
  beneficio text not null
);
insert into public.rangos values
  (1, '🌱', 'Semilla', '{}', 'Acceso a la comunidad'),
  (2, '🕯️', 'Aprendiz', '{"lecciones": 3, "dias_demo": 7}', 'Insignia y reto semanal'),
  (3, '📖', 'Constante', '{"dias_activos": 30, "anotaciones": 20}', 'Insignia de constancia en tu perfil'),
  (4, '🧭', 'Guía', '{"dias_activos": 90, "ayudas": 10}', 'Clase en grupo pequeño cada mes'),
  (5, '🛡️', 'Mentor', '{"elegido": 1}', 'Ayudas a cuidar y moderar la comunidad') on conflict (orden) do nothing;
create index if not exists practicas_usuario on public.practicas (usuario, id desc);
alter table public.perfiles  enable row level security;
alter table public.puntos    enable row level security;
alter table public.practicas enable row level security;
alter table public.rangos    enable row level security;
revoke all on public.perfiles, public.puntos, public.practicas, public.rangos from anon, authenticated;

create or replace function interno.dia(t timestamptz) returns text
language sql stable set search_path = '' as $$ select to_char(t at time zone 'America/Bogota', 'YYYY-MM-DD') $$;

-- El nivel n empieza en 25·n·(n−1) puntos: 0, 50, 150, 300, 500… hasta el 10. docs/perfil.js usa la misma cuenta.
create or replace function interno.nivel(p int) returns int
language sql immutable set search_path = '' as $$ select max(n)::int from generate_series(1, 10) n where 25 * n * (n - 1) <= greatest(p, 0) $$;

create or replace function interno.sumar(de uuid, por text, clave_de text, cuantos int) returns void
language sql security definer set search_path = '' as $$
  insert into public.puntos (usuario, motivo, clave, puntos) values (de, por, clave_de, cuantos) on conflict do nothing
$$;

-- Lo que lleva cada quien para los rangos. Solo sube: faltar un día no quita nada.
create or replace function interno.avance(de uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'lecciones', count(*) filter (where motivo = 'aprender' and clave like 'leccion-%'),
    'dias_demo', count(*) filter (where motivo = 'demo'),
    'dias_activos', count(*) filter (where motivo = 'constancia'),
    'ayudas', count(*) filter (where motivo = 'ayudar'),
    'anotaciones', (select count(*) from public.practicas where usuario = de and nota <> ''),      -- con su motivo; decidir esperar también cuenta
    'elegido', (select count(*) from public.perfiles where usuario = de and mentor))
  from public.puntos where usuario = de
$$;

-- El rango más alto cumplido, con todos los anteriores cumplidos.
create or replace function interno.rango(de uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  with a as (select interno.avance(de) v),
  falta as (select min(r.orden) orden from public.rangos r, a, jsonb_each_text(r.pide) x where coalesce((a.v->>x.key)::int, 0) < x.value::int)
  select jsonb_build_object('orden', r.orden, 'icono', r.icono, 'nombre', r.nombre) from public.rangos r, falta
  where r.orden < coalesce(falta.orden, 1000) order by r.orden desc limit 1
$$;

-- Lo que otros miembros pueden ver de alguien con acceso (vacío si no lo tiene). Nunca su nombre, correo, amigos ni práctica.
create or replace function interno.ficha(de uuid) returns jsonb
language sql stable security definer set search_path = '' as $$
  select jsonb_build_object('usuario', i.usuario, 'nivel', interno.nivel(t.total), 'rango', interno.rango(de), 'puntos', t.total, 'frase', coalesce(p.frase, ''),
    'foto', p.foto, 'color', coalesce(p.color, 0), 'dias', t.dias, 'desde', to_char(i.creado at time zone 'America/Bogota', 'YYYY-MM'))
  from auth.identities d
  join public.invitados i on i.correo = lower(d.identity_data->>'email')
  left join public.perfiles p on p.usuario = de
  cross join lateral (select coalesce(sum(puntos), 0)::int as total, count(*) filter (where motivo = 'constancia') as dias from public.puntos where usuario = de) t
  where d.user_id = de and d.provider = 'google' and coalesce(d.identity_data->>'email_verified', 'false') = 'true'
    and i.usuario is not null and i.activo and (i.prueba_hasta is null or i.prueba_hasta > now())
  limit 1
$$;

create or replace function interno.id_de(nombre_usuario text) returns uuid
language sql stable security definer set search_path = '' as $$
  select d.user_id from public.invitados i join auth.identities d on d.provider = 'google' and lower(d.identity_data->>'email') = i.correo
    and coalesce(d.identity_data->>'email_verified', 'false') = 'true'
  where i.usuario = lower(btrim(nombre_usuario)) limit 1
$$;
revoke all on all functions in schema interno from public;

create or replace function public.ver_perfil(de text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  perform interno.exigir();
  return interno.ficha(interno.id_de(de));
end $$;

create or replace function public.mi_perfil() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare yo uuid := auth.uid();
begin
  perform interno.exigir();
  return interno.ficha(yo) || jsonb_build_object('avance', interno.avance(yo), 'codigo', (select case when not i.enlace_apagado then i.codigo_ref end from interno.invitacion() i),
    'rangos', (select jsonb_agg(to_jsonb(r) order by orden) from public.rangos r),
    'por', (select coalesce(jsonb_object_agg(motivo, n), '{}') from (select motivo, sum(puntos) n from public.puntos where usuario = yo group by motivo) x),
    'aprendido', (select coalesce(jsonb_agg(clave order by clave), '[]') from public.puntos where usuario = yo and motivo = 'aprender'),
    'hoy', exists (select 1 from public.puntos where usuario = yo and motivo = 'demo' and clave = interno.dia(now())),
    'cuenta', (select jsonb_build_object('gano', count(*) filter (where resultado = 'gano'), 'perdio', count(*) filter (where resultado = 'perdio'),
        'espere', count(*) filter (where resultado = 'espere')) from public.practicas where usuario = yo),
    'practicas', (select coalesce(jsonb_agg(to_jsonb(x) - 'usuario' order by x.id desc), '[]') from (select * from public.practicas where usuario = yo order by id desc limit 20) x));
end $$;

-- Lo que llegue vacío (null) queda igual; foto '' la quita. El usuario se cambia cada 14 días como máximo. Sin enlaces ni teléfonos en la frase: por ahí empiezan las estafas.
create or replace function public.guardar_perfil(frase_nueva text, foto_nueva text default null, usuario_nuevo text default null, color_nuevo int default null) returns void
language plpgsql security definer set search_path = '' as $$
declare f text := btrim(regexp_replace(coalesce(frase_nueva, ''), '\s+', ' ', 'g')); u text := lower(btrim(usuario_nuevo)); yo public.invitados;
begin
  perform interno.exigir();
  if f ~* '(https?:|www\.|\.com|t\.me|wa\.me|@)' or length(regexp_replace(f, '[^0-9]', '', 'g')) >= 7 then raise exception 'frase_con_contacto'; end if;
  yo := interno.invitacion();
  insert into public.perfiles (usuario, frase, foto, foto_cambio, color) values (auth.uid(), f, nullif(foto_nueva, ''), case when foto_nueva <> '' then now() end, coalesce(color_nuevo, 0))
  on conflict (usuario) do update set frase = excluded.frase, color = coalesce(color_nuevo, public.perfiles.color),
    foto = case when foto_nueva is null then public.perfiles.foto else excluded.foto end,
    foto_cambio = case when foto_nueva is null then public.perfiles.foto_cambio else excluded.foto_cambio end;
  if u is not null and u <> yo.usuario then
    if u !~ '^[a-z0-9._]{3,20}$' then raise exception 'usuario_invalido'; end if;
    if not yo.es_admin and u ~ '(admin|soporte|moderador|oficial|velitas|lector)' then raise exception 'usuario_ocupado'; end if;       -- para que nadie se haga pasar por el equipo
    if exists (select 1 from public.perfiles where usuario = auth.uid() and usuario_cambio > now() - interval '14 days') then raise exception 'usuario_reciente'; end if;
    begin update public.invitados set usuario = u where correo = yo.correo;
    exception when unique_violation then raise exception 'usuario_ocupado'; end;
    update public.perfiles set usuario_cambio = now() where usuario = auth.uid();
  end if;
end $$;

-- Anotar en el registro suma 10 puntos una vez al día, sin importar cuántas operaciones ni cómo terminaron.
create or replace function public.anotar_practica(mercado_de text, resultado_de text, nota_de text default '') returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if (select count(*) from public.practicas where usuario = auth.uid() and cuando > now() - interval '1 day') >= 30 then raise exception 'demasiados'; end if;
  insert into public.practicas (usuario, mercado, resultado, nota) values (auth.uid(), btrim(mercado_de), resultado_de, btrim(coalesce(nota_de, '')));
  perform interno.sumar(auth.uid(), 'demo', interno.dia(now()), 10);
end $$;

create or replace function public.borrar_practica(cual bigint) returns void
language plpgsql security definer set search_path = '' as $$
declare d text;
begin
  perform interno.exigir();
  delete from public.practicas where id = cual and usuario = auth.uid() returning interno.dia(cuando) into d;
  if d is not null and not exists (select 1 from public.practicas where usuario = auth.uid() and interno.dia(cuando) = d) then
    delete from public.puntos where usuario = auth.uid() and motivo = 'demo' and clave = d;
  end if;
end $$;

-- Lecciones de Velitas (20) y estrategias leídas (5). Lo dice la app de la persona: sirve para animar, no para dar permisos.
create or replace function public.anotar_aprendido(que text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir();
  if que ~ '^leccion-([1-9]|1[0-2])$' then perform interno.sumar(auth.uid(), 'aprender', que, 20);
  elsif que ~ '^estrategia-(hor|gig|reb|r30|zon)$' then perform interno.sumar(auth.uid(), 'aprender', que, 5);
  else raise exception 'no_existe'; end if;
end $$;

create or replace function public.quitar_foto(de text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  perform interno.exigir(true);
  update public.perfiles set foto = null, foto_cambio = null where usuario = interno.id_de(de);
end $$;

create or replace function public.nombrar_mentor(de text, si boolean) returns void
language plpgsql security definer set search_path = '' as $$
declare quien uuid := interno.id_de(de);
begin
  perform interno.exigir(true);
  if si and coalesce((interno.rango(quien)->>'orden')::int, 0) < 4 then raise exception 'falta_rango'; end if;
  insert into public.perfiles (usuario, mentor) values (quien, si) on conflict (usuario) do update set mentor = excluded.mentor;
end $$;

-- Días activos desde antes de que existieran los puntos.
insert into public.puntos (usuario, motivo, clave, puntos)
  select distinct usuario, 'constancia', interno.dia(cuando), 2 from public.eventos on conflict do nothing;

revoke all on function public.ver_perfil(text), public.mi_perfil(), public.guardar_perfil(text, text, text, int), public.anotar_practica(text, text, text),
  public.borrar_practica(bigint), public.anotar_aprendido(text), public.quitar_foto(text), public.nombrar_mentor(text, boolean) from public, anon;
grant execute on function public.ver_perfil(text), public.mi_perfil(), public.guardar_perfil(text, text, text, int), public.anotar_practica(text, text, text),
  public.borrar_practica(bigint), public.anotar_aprendido(text), public.quitar_foto(text), public.nombrar_mentor(text, boolean) to authenticated;
