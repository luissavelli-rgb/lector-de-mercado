\set ON_ERROR_STOP on
create function pg_temp.falla(orden text, esperado text) returns void language plpgsql as $$
begin
  begin execute orden;
  exception when others then
    if sqlerrm not like '%' || esperado || '%' then raise exception 'ESPERABA % PERO SALIÓ %', esperado, sqlerrm; end if;
    raise notice 'ok: % -> %', orden, esperado; return;
  end;
  raise exception 'NO FALLÓ: %', orden;
end $$;
create function pg_temp.igual(a anyelement, b anyelement, que text) returns void language plpgsql as $$
begin if a is distinct from b then raise exception '%: % <> %', que, a, b; end if; raise notice 'ok: %', que; end $$;
create function pg_temp.soy(n int) returns void language sql as $$
  select set_config('request.jwt.claim.sub', case when n = 0 then '' else '00000000-0000-0000-0000-00000000000' || n end, false) $$;

insert into auth.users select ('00000000-0000-0000-0000-00000000000' || n)::uuid from generate_series(1, 6) n;
insert into auth.identities values
 ('00000000-0000-0000-0000-000000000001', 'google', '{"email":"Admin@x.co","email_verified":true}'),
 ('00000000-0000-0000-0000-000000000002', 'google', '{"email":"ana@x.co","email_verified":true}'),
 ('00000000-0000-0000-0000-000000000003', 'google', '{"email":"extrana@x.co","email_verified":true}'),
 ('00000000-0000-0000-0000-000000000004', 'email',  '{"email":"ana@x.co","email_verified":true}'),   -- se hace pasar por Ana
 ('00000000-0000-0000-0000-000000000005', 'google', '{"email":"beto@x.co","email_verified":true}'),
 ('00000000-0000-0000-0000-000000000006', 'google', '{"email":"caro@x.co","email_verified":true,"full_name":"Caro Ruiz"}');
insert into invitados (correo, nombre, es_admin) values ('admin@x.co', 'Admin', true);
insert into datos_vivos values ('estado.json', '{"a":1}');

set role anon;
select pg_temp.falla('select mi_cuenta()', 'permission denied');
select pg_temp.falla('select leer_datos(''estado.json'')', 'permission denied');
select pg_temp.falla('select * from datos_vivos', 'permission denied');
set role authenticated;
select pg_temp.soy(3);
select pg_temp.igual(mi_cuenta()->>'invitado', 'false', 'extraña no invitada');
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
select pg_temp.falla('select aceptar_politica(''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.falla('select * from invitados', 'permission denied');
select pg_temp.falla('select * from eventos', 'permission denied');
select pg_temp.falla('insert into datos_vivos values (''x'', ''1'')', 'permission denied');
select pg_temp.falla('select interno.acepto()', 'permission denied');
select pg_temp.soy(1);
select pg_temp.falla('select resumen_uso(30)', 'falta_permiso');
select pg_temp.falla('select aceptar_politica(''2027-01-01'', false)', 'mayor_de_edad');
select pg_temp.falla('select aceptar_politica(''2020'', true)', 'version_vieja');
select aceptar_politica('2027-01-01', true);
select invitar(' Ana@X.co ', 'Ana'), invitar('beto@x.co', 'Beto');
select pg_temp.falla('select invitar(''sincorreo'', '''')', 'check');
select pg_temp.falla('select quitar_invitacion(''ADMIN@x.co'')', 'eres_tu');
select pg_temp.soy(4);
select pg_temp.igual(mi_cuenta()->>'invitado', 'false', 'correo de Ana sin Google no entra');
select pg_temp.soy(2);
select pg_temp.falla('select leer_datos(''estado.json'')', 'falta_permiso');
select aceptar_politica('2027-01-01', true);
select pg_temp.igual(leer_datos('estado.json')->'contenido'->>'a', '1', 'Ana lee los datos');
select pg_temp.igual(leer_datos('estado.json', (leer_datos('estado.json')->>'actualizado')::timestamptz)->>'contenido', null, 'sin cambios no repite el contenido');
select pg_temp.falla('select borrar_viejo()', 'permission denied');
select pg_temp.falla('select resumen_uso(30)', 'solo_admin');
select pg_temp.falla('select invitar(''z@x.co'', '''')', 'solo_admin');
select registrar_uso('[{"visita":"10000000-0000-0000-0000-000000000000","tipo":"entrada"},
 {"visita":"10000000-0000-0000-0000-000000000000","tipo":"seccion","detalle":"inicio"},
 {"visita":"10000000-0000-0000-0000-000000000000","tipo":"seccion","detalle":"trades"},
 {"visita":"10000000-0000-0000-0000-000000000000","tipo":"senal","detalle":"hor"}]');
select pg_temp.falla('select registrar_uso(''[{"visita":"10000000-0000-0000-0000-000000000000","tipo":"saldo"}]'')', 'check');
select pg_temp.falla('select registrar_uso(''{}'')', 'lista_invalida');
select enviar_comentario(' No entendí el 54% ', 'inicio');
select pg_temp.falla('select enviar_comentario(''  '', '''')', 'check');
reset role;
insert into eventos (usuario, cuando, visita, tipo, detalle) values
 ('00000000-0000-0000-0000-000000000002', now() - interval '3 days', gen_random_uuid(), 'seccion', 'inicio'),
 ('00000000-0000-0000-0000-000000000002', now() - interval '13 months', gen_random_uuid(), 'seccion', 'viejo');
set role authenticated;
select pg_temp.soy(1);
select registrar_uso('[{"visita":"20000000-0000-0000-0000-000000000000","tipo":"seccion","detalle":"admin"}]');
create temp table r as select resumen_uso(30) j;
select pg_temp.igual(j->>'activos', '1', 'una persona activa (la admin no cuenta)'), pg_temp.igual(j->>'vuelven', '1', 'volvió otro día'),
  pg_temp.igual(j->>'visitas', '2', 'visitas'), pg_temp.igual(jsonb_array_length(j->'personas'), 3, 'tres invitadas'),
  pg_temp.igual(j->'secciones'->0->>'nombre', 'inicio', 'sección más usada'),
  pg_temp.igual(jsonb_array_length(j->'salidas'), 2, 'última pantalla por visita'),
  pg_temp.igual(j->'comentarios'->0->>'texto', 'No entendí el 54%', 'comentario') from r;
select quitar_invitacion('ana@x.co');
select pg_temp.soy(2);
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
select borrar_mi_cuenta();
select pg_temp.soy(1);
select pg_temp.falla('select borrar_mi_cuenta()', 'ultimo_admin');
reset role;
set role service_role;
select borrar_viejo();
reset role;
select pg_temp.igual((select count(*) from eventos where usuario::text like '%2'), 0::bigint, 'uso de Ana borrado'),
  pg_temp.igual((select count(*) from comentarios), 0::bigint, 'comentarios borrados'),
  pg_temp.igual((select count(*) from eventos where detalle = 'viejo'), 0::bigint, 'más de 12 meses borrado'),
  pg_temp.igual((select count(*) from invitados where correo = 'ana@x.co'), 0::bigint, 'su correo también se borra');

-- enlace para registrarse
set role anon;
select pg_temp.falla('select registrarme(''x'', ''caro'', ''2027-01-01'', true)', 'permission denied');
select pg_temp.falla('select enlace()', 'permission denied');
set role authenticated;
select pg_temp.soy(1);
select pg_temp.igual((select mi_cuenta()->>'usuario'), null, 'la admin todavía no tiene usuario');
select registrarme('', 'Admin', '2027-01-01', true);
select pg_temp.igual((select mi_cuenta()->>'usuario'), 'admin', 'quien ya estaba invitado elige usuario sin enlace');
create temp table k as select enlace()->>'codigo' c;
select pg_temp.soy(6);
select pg_temp.falla('select enlace()', 'sin_invitacion');
select pg_temp.falla('select registrarme(''malo'', ''caro'', ''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.falla('select registrarme(null, ''caro'', ''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.falla(format('select registrarme(%L, ''c a'', ''2027-01-01'', true)', c), 'usuario_invalido') from k;
select pg_temp.falla(format('select registrarme(%L, ''ADMIN'', ''2027-01-01'', true)', c), 'usuario_ocupado') from k;
select pg_temp.falla(format('select registrarme(%L, ''caro'', ''2027-01-01'', false)', c), 'mayor_de_edad') from k;
select pg_temp.igual(mi_cuenta()->>'invitado', 'false', 'un registro fallido no deja cuenta');
select registrarme(c, ' Caro.R ', '2027-01-01', true) from k;
select pg_temp.igual(mi_cuenta() - 'version', '{"invitado":false,"nombre":"Caro Ruiz","usuario":"caro.r","pendiente":true,"por_aprobar":null,"es_admin":false,"acepto":true,"fuera":false,"abierto":true}'::jsonb, 'Caro queda por aprobar');
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
select pg_temp.falla('select invitar(''caro@x.co'', '''')', 'sin_invitacion');
select pg_temp.falla('select solicitudes_nuevas()', 'permission denied');
reset role; set role service_role;
select pg_temp.igual(solicitudes_nuevas(true), 1, 'el bot ve una solicitud'), pg_temp.igual(solicitudes_nuevas(), 0, 'no se avisa dos veces');
reset role; set role authenticated;
select pg_temp.soy(1);
select pg_temp.igual(mi_cuenta()->>'por_aprobar', '1', 'la admin ve una por aprobar');
select invitar('caro@x.co', '');
select pg_temp.igual(mi_cuenta()->>'por_aprobar', '0', 'aprobada');
select pg_temp.soy(6);
select pg_temp.igual(mi_cuenta()->>'invitado', 'true', 'Caro ya entra');
select pg_temp.igual(leer_datos('estado.json')->'contenido'->>'a', '1', 'Caro lee los datos');
select pg_temp.falla('select enlace(''cambiar'')', 'solo_admin');
select pg_temp.soy(4);
select pg_temp.falla(format('select registrarme(%L, ''falsa'', ''2027-01-01'', true)', c), 'sin_invitacion') from k;
select pg_temp.soy(1);
select quitar_invitacion('caro@x.co');
select pg_temp.soy(6);
select pg_temp.igual(puedo_registrarme(c), false, 'a quien se quitó, el enlace no le devuelve el acceso') from k;
select pg_temp.falla(format('select registrarme(%L, ''caro2'', ''2027-01-01'', true)', c), 'sin_invitacion') from k;
select pg_temp.soy(3);
select pg_temp.igual(puedo_registrarme(c), true, 'el enlace encendido sirve') from k;
select pg_temp.soy(1);
select pg_temp.igual((select enlace('apagar')->>'activo'), 'false', 'enlace apagado');
select pg_temp.soy(3);
select pg_temp.igual(puedo_registrarme(c), false, 'enlace apagado no registra') from k;
select pg_temp.soy(1);
select enlace('encender');
select pg_temp.igual((select enlace('cambiar')->>'codigo') <> c, true, 'enlace nuevo') from k;
select pg_temp.falla('select enlace(''otra'')', 'accion_invalida');
select pg_temp.soy(3);
select pg_temp.igual(puedo_registrarme(c), false, 'el enlace viejo ya no sirve') from k;
select pg_temp.soy(1);
select pg_temp.falla('select * from estado_bot', 'permission denied');
-- solicitud con datos, con y sin enlace
select pg_temp.soy(6);
select pg_temp.igual(mi_cuenta()->>'fuera', 'true', 'a quien se quitó se le dice que no tiene acceso');
select pg_temp.falla('select solicitar(''x'', ''caro3'', ''Caro Ruiz'', ''Ana'', '''', ''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.soy(4);
select pg_temp.falla('select solicitar(''x'', ''falsa'', ''Falsa'', ''Ana'', '''', ''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.soy(3);
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2027-01-01'', false)', 'mayor_de_edad');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2020'', true)', 'version_vieja');
select pg_temp.falla('select solicitar(null, ''extrana'', '' '', ''Ana'', '''', ''2027-01-01'', true)', 'faltan_datos');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', null, '''', ''2027-01-01'', true)', 'faltan_datos');
select pg_temp.falla('select solicitar(null, ''admin'', ''Ex Traña'', ''Ana'', '''', ''2027-01-01'', true)', 'usuario_ocupado');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', ''300 12'', ''2027-01-01'', true)', 'check');
select pg_temp.falla('select solicitudes_por_avisar()', 'permission denied');
select pg_temp.soy(1); select enlace('apagar'); select pg_temp.soy(3);
select pg_temp.igual(mi_cuenta()->>'abierto', 'false', 'apagado, la app lo sabe');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2027-01-01'', true)', 'sin_invitacion');
select pg_temp.soy(1); select enlace('encender'); select pg_temp.soy(3);
select solicitar(null, 'extrana', ' Ex Traña ', 'Ana', '+573001234567', '2027-01-01', true);
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'sin enlace queda en espera');
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
reset role; set role service_role;
select pg_temp.igual(solicitudes_por_avisar(), '[{"correo":"extrana@x.co","nombre":"Ex Traña","invito":"Ana"}]'::jsonb, 'el bot sabe quién es, sin el teléfono');
select pg_temp.igual(solicitudes_por_avisar(array['otra@x.co']), '[{"correo":"extrana@x.co","nombre":"Ex Traña","invito":"Ana"}]'::jsonb, 'solo marca las avisadas');
select pg_temp.igual(solicitudes_por_avisar(array['extrana@x.co']), '[]'::jsonb, 'no se avisa dos veces');
reset role; set role authenticated; select pg_temp.soy(1);
select pg_temp.igual((select x->>'con_enlace' || (x->>'telefono') || (x->>'invito') from jsonb_array_elements(resumen_uso(30)->'personas') x where x->>'pendiente' = 'true'), 'false+573001234567Ana', 'quien aprueba ve los datos');
select quitar_invitacion('extrana@x.co');
select pg_temp.igual((select (x->>'telefono') || (x->>'invito') from jsonb_array_elements(resumen_uso(30)->'personas') x where x->>'correo' = 'extrana@x.co'), '', 'al rechazar se borran sus datos');
-- 📷 fotos: límite por persona y total
select pg_temp.falla('select * from fotos', 'permission denied');
select pg_temp.falla('select devolver_foto(1)', 'permission denied');
reset role;
update ajustes set valor = '2' where clave = 'fotos_por_persona';
update ajustes set valor = '3' where clave = 'fotos_total';
insert into fotos (usuario, cuando) values ('00000000-0000-0000-0000-000000000001', now() - interval '2 days');
set role anon;
select pg_temp.falla('select pedir_foto()', 'permission denied');
set role authenticated;
select pg_temp.soy(3);
select pg_temp.falla('select pedir_foto()', 'sin_invitacion');
select pg_temp.soy(1);
create temp table f as select pedir_foto() r;
select pg_temp.igual((select r->>'quedan' from f), '1', 'la foto de hace dos días no cuenta');
select pg_temp.igual(pedir_foto()->>'quedan', '0', 'segunda foto');
select pg_temp.falla('select pedir_foto()', 'limite_persona');
grant select on f to service_role;
reset role; set role service_role;
select devolver_foto((select (r->>'id')::bigint from f));
reset role; set role authenticated;
select pg_temp.igual(pedir_foto()->>'quedan', '0', 'la foto devuelta se puede volver a usar');
reset role;
update ajustes set valor = '9' where clave = 'fotos_por_persona';
update ajustes set valor = '2' where clave = 'fotos_total';
set role authenticated;
select pg_temp.falla('select pedir_foto()', 'limite_total');
select pg_temp.falla('select * from datos_vivos', 'permission denied');
\echo TODO BIEN
