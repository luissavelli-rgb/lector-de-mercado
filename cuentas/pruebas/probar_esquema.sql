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
select pg_temp.falla('select aceptar_politica(''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.falla('select * from invitados', 'permission denied');
select pg_temp.falla('select * from eventos', 'permission denied');
select pg_temp.falla('insert into datos_vivos values (''x'', ''1'')', 'permission denied');
select pg_temp.falla('select interno.acepto()', 'permission denied');
select pg_temp.soy(1);
select pg_temp.falla('select resumen_uso(30)', 'falta_permiso');
select pg_temp.falla('select aceptar_politica(''2027-01-03'', false)', 'mayor_de_edad');
select pg_temp.falla('select aceptar_politica(''2020'', true)', 'version_vieja');
select aceptar_politica('2027-01-03', true);
select invitar(' Ana@X.co ', 'Ana'), invitar('beto@x.co', 'Beto');
select pg_temp.falla('select invitar(''sincorreo'', '''')', 'check');
select pg_temp.falla('select quitar_invitacion(''ADMIN@x.co'')', 'eres_tu');
select pg_temp.soy(4);
select pg_temp.igual(mi_cuenta()->>'invitado', 'false', 'correo de Ana sin Google no entra');
select pg_temp.soy(2);
select pg_temp.falla('select leer_datos(''estado.json'')', 'falta_permiso');
select aceptar_politica('2027-01-03', true);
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
select pg_temp.falla('select registrarme(''x'', ''caro'', ''2027-01-03'', true)', 'permission denied');
select pg_temp.falla('select enlace()', 'permission denied');
set role authenticated;
select pg_temp.soy(1);
select pg_temp.igual((select mi_cuenta()->>'usuario'), null, 'la admin todavía no tiene usuario');
select registrarme('', 'Admin', '2027-01-03', true);
select pg_temp.igual((select mi_cuenta()->>'usuario'), 'admin', 'quien ya estaba invitado elige usuario sin enlace');
create temp table k as select enlace()->>'codigo' c;
select pg_temp.soy(6);
select pg_temp.falla('select enlace()', 'sin_invitacion');
select pg_temp.falla('select registrarme(''malo'', ''caro'', ''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.falla('select registrarme(null, ''caro'', ''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.falla(format('select registrarme(%L, ''c a'', ''2027-01-03'', true)', c), 'usuario_invalido') from k;
select pg_temp.falla(format('select registrarme(%L, ''ADMIN'', ''2027-01-03'', true)', c), 'usuario_ocupado') from k;
select pg_temp.falla(format('select registrarme(%L, ''caro'', ''2027-01-03'', false)', c), 'mayor_de_edad') from k;
select pg_temp.igual(mi_cuenta()->>'invitado', 'false', 'un registro fallido no deja cuenta');
select registrarme(c, ' Caro.R ', '2027-01-03', true) from k;
select pg_temp.igual(mi_cuenta() - 'version', '{"invitado":false,"nombre":"Caro Ruiz","usuario":"caro.r","pendiente":true,"por_aprobar":null,"es_admin":false,"acepto":true,"fuera":false,"abierto":true,"prueba_hasta":null,"terminada":false,"sigue":false,"prueba_entrada":"aprobar"}'::jsonb, 'Caro queda por aprobar');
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
select pg_temp.falla(format('select registrarme(%L, ''falsa'', ''2027-01-03'', true)', c), 'sin_invitacion') from k;
select pg_temp.soy(1);
select quitar_invitacion('caro@x.co');
select pg_temp.soy(6);
select pg_temp.igual(puedo_registrarme(c), false, 'a quien se quitó, el enlace no le devuelve el acceso') from k;
select pg_temp.falla(format('select registrarme(%L, ''caro2'', ''2027-01-03'', true)', c), 'sin_invitacion') from k;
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
select pg_temp.falla('select solicitar(''x'', ''caro3'', ''Caro Ruiz'', ''Ana'', '''', ''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.soy(4);
select pg_temp.falla('select solicitar(''x'', ''falsa'', ''Falsa'', ''Ana'', '''', ''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.soy(3);
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2027-01-03'', false)', 'mayor_de_edad');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2020'', true)', 'version_vieja');
select pg_temp.falla('select solicitar(null, ''extrana'', '' '', ''Ana'', '''', ''2027-01-03'', true)', 'faltan_datos');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', null, '''', ''2027-01-03'', true)', 'faltan_datos');
select pg_temp.falla('select solicitar(null, ''admin'', ''Ex Traña'', ''Ana'', '''', ''2027-01-03'', true)', 'usuario_ocupado');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', ''300 12'', ''2027-01-03'', true)', 'check');
select pg_temp.falla('select solicitudes_por_avisar()', 'permission denied');
select pg_temp.soy(1); select enlace('apagar'); select pg_temp.soy(3);
select pg_temp.igual(mi_cuenta()->>'abierto', 'false', 'apagado, la app lo sabe');
select pg_temp.falla('select solicitar(null, ''extrana'', ''Ex Traña'', ''Ana'', '''', ''2027-01-03'', true)', 'sin_invitacion');
select pg_temp.soy(1); select enlace('encender'); select pg_temp.soy(3);
select solicitar(null, 'extrana', ' Ex Traña ', 'Ana', '+573001234567', '2027-01-03', true);
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'sin enlace queda en espera');
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
reset role; set role service_role;
select pg_temp.igual(solicitudes_por_avisar(), '[{"correo":"extrana@x.co","nombre":"Ex Traña","invito":"Ana","tipo":"pide"}]'::jsonb, 'el bot sabe quién es, sin el teléfono');
select pg_temp.igual(solicitudes_por_avisar(array['otra@x.co']), '[{"correo":"extrana@x.co","nombre":"Ex Traña","invito":"Ana","tipo":"pide"}]'::jsonb, 'solo marca las avisadas');
select pg_temp.igual(solicitudes_por_avisar(array['extrana@x.co']), '[]'::jsonb, 'no se avisa dos veces');
reset role; set role authenticated; select pg_temp.soy(1);
select pg_temp.igual((select x->>'con_enlace' || (x->>'telefono') || (x->>'invito') from jsonb_array_elements(resumen_uso(30)->'personas') x where x->>'pendiente' = 'true'), 'false+573001234567Ana', 'quien aprueba ve los datos');
select quitar_invitacion('extrana@x.co');
select pg_temp.igual((select (x->>'telefono') || (x->>'invito') from jsonb_array_elements(resumen_uso(30)->'personas') x where x->>'correo' = 'extrana@x.co'), '', 'al rechazar se borran sus datos');
-- prueba gratis y referidos
reset role;
insert into auth.users select ('00000000-0000-0000-0000-00000000000' || n)::uuid from generate_series(7, 9) n;
insert into auth.identities select ('00000000-0000-0000-0000-00000000000' || n)::uuid, 'google', jsonb_build_object('email', 'p' || n || '@x.co', 'email_verified', true) from generate_series(7, 9) n;
update ajustes set valor = 'enlace' where clave = 'prueba_entrada';
create temp table g as select (select valor from ajustes where clave = 'enlace_codigo') c, (select codigo_ref from invitados where correo = 'admin@x.co') ref;
grant select on g to authenticated;
set role authenticated; select pg_temp.soy(7);
select solicitar(c, 'siete', 'Siete Uno', 'nadie conocido', '', '2027-01-03', true) from g;
select pg_temp.igual((mi_cuenta()->>'invitado') || (mi_cuenta()->>'pendiente') || (mi_cuenta()->>'terminada'), 'truefalsefalse', 'con el enlace entra de una vez');
select pg_temp.igual((mi_cuenta()->>'prueba_hasta')::timestamptz::date, (now() + interval '7 days')::date, 'por 7 días');
select pg_temp.igual(leer_datos('estado.json')->'contenido'->>'a', '1', 'en prueba lee los datos');
select pg_temp.igual(pedir_foto()->>'quedan', '2', 'en prueba, 3 fotos al día');
select pg_temp.falla('select dar_acceso(''p7@x.co'', 30)', 'solo_admin');
create temp table m7 as select mis_referidos()->>'codigo' c; grant select on m7 to authenticated;
select pg_temp.soy(8);
select pg_temp.igual(quien_invita(c), 'siete', 'el código dice quién invita') from m7;
select pg_temp.igual(quien_invita('siete'), null, 'no sirve para averiguar usuarios');
select solicitar(null, 'ocho', 'Ocho Dos', 'siete', '', '2027-01-03', true, c) from m7;
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'con modo enlace, el de un miembro espera aprobación');
select pg_temp.falla('select mis_referidos()', 'sin_invitacion');
select borrar_mi_cuenta();
reset role; insert into auth.users values ('00000000-0000-0000-0000-000000000008'); insert into auth.identities values ('00000000-0000-0000-0000-000000000008', 'google', '{"email":"p8@x.co","email_verified":true}');
update ajustes set valor = 'enlaces' where clave = 'prueba_entrada';
set role authenticated; select pg_temp.soy(8);
select solicitar(null, 'ocho', 'Ocho Dos', 'siete', '', '2027-01-03', true, c) from m7;
select pg_temp.igual(mi_cuenta()->>'invitado', 'true', 'con modo enlaces, el de un miembro entra');
select pg_temp.soy(7); select pg_temp.falla('select enlace_de(''p7@x.co'', true)', 'solo_admin');
select pg_temp.soy(1); select enlace_de('p7@x.co', true); select pg_temp.falla('select enlace_de(''nadie@x.co'', true)', 'no_existe');
select pg_temp.soy(7); select pg_temp.igual(mis_referidos()->>'apagado', 'true', 'el miembro ve que su enlace está apagado');
select pg_temp.soy(9); select pg_temp.igual(quien_invita(c), null, 'un enlace apagado no sirve') from m7;
begin; select solicitar(null, 'nueve', 'Nueve Tres', 'siete', '', '2027-01-03', true, c) from m7;
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'con el enlace apagado, espera aprobación'); rollback;
begin; select solicitar(null, 'nueve', 'Nueve Tres', 'siete', '', '2027-01-03', true, 'siete');
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'mandar el usuario como código no da entrada'); rollback;
select pg_temp.soy(1); select enlace_de('p7@x.co', false);
select pg_temp.soy(9);
select solicitar(null, 'nueve', 'Nueve Tres', ' @Siete ', '', '2027-01-03', true);
select pg_temp.igual(mi_cuenta()->>'pendiente', 'true', 'escribir un usuario no da entrada directa');
select pg_temp.soy(7);
select pg_temp.igual(mis_referidos() - 'codigo' - 'apagado', '{"activas":1,"pidieron":2}'::jsonb, 'cuenta a quienes trajo, por enlace y escrito');
reset role; set role service_role;
select pg_temp.igual((select string_agg(x->>'tipo', ',' order by x->>'correo') from jsonb_array_elements(solicitudes_por_avisar()) x), 'prueba,prueba,pide', 'avisa quién empezó y quién pide');
select solicitudes_por_avisar(array['p7@x.co','p8@x.co','p9@x.co']);
reset role; update invitados set prueba_hasta = now() - interval '1 minute' where correo = 'p7@x.co';
set role authenticated; select pg_temp.soy(7);
select pg_temp.igual(mi_cuenta()->>'terminada', 'true', 'la prueba termina sola');
select pg_temp.falla('select leer_datos(''estado.json'')', 'sin_invitacion');
select pg_temp.falla('select pedir_foto()', 'sin_invitacion');
select pg_temp.falla(format('select solicitar(%L, ''otra'', ''Siete Uno'', ''Ana'', '''', ''2027-01-03'', true)', c), 'sin_invitacion') from g;
select quiero_seguir();
select pg_temp.igual(mi_cuenta()->>'sigue', 'true', 'dice que quiere seguir');
reset role; set role service_role;
select pg_temp.igual(solicitudes_por_avisar()->0->>'tipo', 'sigue', 'y se avisa'), pg_temp.igual(solicitudes_por_avisar(array['p7@x.co']), '[]'::jsonb, 'una sola vez');
reset role; set role authenticated; select pg_temp.soy(1);
select pg_temp.igual((select (x->>'referido_por') || (x->>'trajo') from jsonb_array_elements(resumen_uso(30)->'personas') x where x->>'correo' = 'p8@x.co'), 'siete0', 'la admin ve quién la trajo');
select dar_acceso('p7@x.co', 7); select pg_temp.falla('select dar_acceso(''nadie@x.co'', 7)', 'no_existe'); select pg_temp.falla('select dar_acceso(''p7@x.co'', 0)', 'dias_invalidos');
select pg_temp.soy(7); select pg_temp.igual(mi_cuenta()->>'invitado', 'true', 'con 7 días más vuelve a entrar');
reset role; update invitados set prueba_hasta = now() - interval '1 day' where correo = 'p7@x.co'; set role authenticated; select pg_temp.soy(7);
select borrar_mi_cuenta();
reset role; insert into auth.users values ('00000000-0000-0000-0000-000000000007'); insert into auth.identities values ('00000000-0000-0000-0000-000000000007', 'google', '{"email":"P7@x.co","email_verified":true}');
select pg_temp.igual((select count(*) from pruebas_usadas where huella like '%p7%'), 0::bigint, 'la huella no es el correo');
set role authenticated; select pg_temp.soy(7);
select solicitar(c, 'siete', 'Siete Uno', 'Ana', '', '2027-01-03', true) from g;
select pg_temp.igual(mi_cuenta()->>'terminada', 'true', 'borrar la cuenta no regala otra prueba');
select pg_temp.soy(1); select dar_acceso('p7@x.co');
select pg_temp.soy(7); select pg_temp.igual((mi_cuenta()->>'invitado') || coalesce(mi_cuenta()->>'prueba_hasta', '-'), 'true-', 'acceso sin límite');
reset role; delete from fotos; update ajustes set valor = 'aprobar' where clave = 'prueba_entrada'; set role authenticated; select pg_temp.soy(1);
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
-- perfiles, niveles y registro de práctica
select pg_temp.falla('select * from perfiles', 'permission denied'); select pg_temp.falla('select * from puntos', 'permission denied'); select pg_temp.falla('select * from practicas', 'permission denied');
select pg_temp.falla('select interno.sumar(auth.uid(), ''ayudar'', ''x'', 50)', 'permission denied');
select pg_temp.soy(3); select pg_temp.falla('select mi_perfil()', 'sin_invitacion'); select pg_temp.falla('select ver_perfil(''siete'')', 'sin_invitacion');
select pg_temp.soy(7);
select pg_temp.igual((mi_perfil()->>'nivel') || '-' || (mi_perfil()->>'puntos'), '1-0', 'empieza en nivel 1 con 0 puntos');
select anotar_practica('EUR/USD', 'perdio', 'Entré tarde'); select anotar_practica('USD/JPY', 'gano'); select anotar_practica('Oro', 'espere');
select pg_temp.igual(mi_perfil()->'cuenta', '{"gano":1,"perdio":1,"espere":1}'::jsonb, 'cuenta cada práctica');
select pg_temp.igual((mi_perfil()->>'puntos') || (mi_perfil()->>'hoy'), '10true', 'practicar más veces el mismo día no da más puntos');
select pg_temp.falla('select anotar_practica(''EUR/USD'', ''x'')', 'practicas_resultado_check');
select anotar_aprendido('leccion-1'); select anotar_aprendido('leccion-1'); select anotar_aprendido('leccion-2'); select anotar_aprendido('estrategia-gig');
select pg_temp.falla('select anotar_aprendido(''leccion-13'')', 'no_existe'); begin; select anotar_aprendido('leccion-12'); select pg_temp.igual(mi_perfil()->'avance'->>'lecciones', '3', 'la lección 12 cuenta'); rollback;
select pg_temp.igual((mi_perfil()->>'nivel') || '-' || (mi_perfil()->>'puntos'), '2-55', 'lo aprendido suma una vez y sube de nivel');
select pg_temp.igual((mi_perfil()->'rango'->>'nombre') || (mi_perfil()->'avance')::text, 'Semilla{"ayudas": 0, "elegido": 0, "dias_demo": 1, "lecciones": 2, "anotaciones": 1, "dias_activos": 0}', 'avance para los rangos');
select registrar_uso('[{"visita":"00000000-0000-0000-0000-0000000000aa","tipo":"entrada"}]'), registrar_uso('[{"visita":"00000000-0000-0000-0000-0000000000aa","tipo":"entrada"}]');
select pg_temp.igual((mi_perfil()->>'puntos') || (mi_perfil()->'avance'->>'dias_activos'), '571', 'un día activo suma una vez');
reset role; insert into puntos select '00000000-0000-0000-0000-000000000007', 'ayudar', 'r' || n, 1 from generate_series(1, 10) n;
insert into puntos select '00000000-0000-0000-0000-000000000007', 'constancia', 'd' || n, 1 from generate_series(1, 89) n; set role authenticated;
select pg_temp.igual(mi_perfil()->'rango'->>'nombre', 'Semilla', 'no se salta un rango'); select anotar_aprendido('leccion-3');
reset role; insert into puntos select '00000000-0000-0000-0000-000000000007', 'demo', 'd' || n, 1 from generate_series(1, 6) n; set role authenticated;
select pg_temp.igual(mi_perfil()->'rango'->>'nombre', 'Aprendiz', 'lecciones y días de práctica dan Aprendiz');
select pg_temp.soy(1); select pg_temp.falla('select nombrar_mentor(''siete'', true)', 'falta_rango'); select pg_temp.soy(7);
reset role; insert into practicas (usuario, mercado, resultado, nota) select '00000000-0000-0000-0000-000000000007', 'Oro', 'espere', 'sin señal' from generate_series(1, 19); set role authenticated;
select pg_temp.igual(mi_perfil()->'rango'->>'nombre', 'Guía', 'con todo cumplido llega a Guía'); select pg_temp.falla('select nombrar_mentor(''siete'', true)', 'solo_admin');
select pg_temp.soy(1); select nombrar_mentor('siete', true); select pg_temp.igual(ver_perfil('siete')->'rango'->>'nombre', 'Mentor', 'la admin elige Mentor'); select nombrar_mentor('siete', false); select pg_temp.soy(7);
reset role; delete from practicas where nota = 'sin señal'; delete from puntos where puntos in (1, 2) or clave = 'leccion-3'; set role authenticated;
select guardar_perfil('  Aprendo   con calma ', 'data:image/jpeg;base64,/9j/AAAA'); select guardar_perfil('Aprendo con calma', null, null, 4); select guardar_perfil('Aprendo con calma');
select pg_temp.falla('select guardar_perfil('''', null, ''a b'')', 'usuario_invalido'); select pg_temp.falla('select guardar_perfil('''', null, ''soporte.lector'')', 'usuario_ocupado'); select pg_temp.falla('select guardar_perfil('''', null, ''Admin'')', 'usuario_ocupado'); select pg_temp.falla('select guardar_perfil('''', null, ''ocho'')', 'usuario_ocupado');
begin; select guardar_perfil('Hola', null, ' Siete.Dos '); select pg_temp.igual((mi_perfil()->>'usuario') || (mi_cuenta()->>'usuario'), 'siete.dossiete.dos', 'cambia su usuario'); select pg_temp.falla('select guardar_perfil('''', null, ''otro.mas'')', 'usuario_reciente'); rollback;
select pg_temp.falla('select guardar_perfil('''', ''data:image/svg+xml;base64,AAAA'')', 'perfiles_foto_check');
select pg_temp.falla('select guardar_perfil('''', ''data:image/jpeg;base64,AA" onerror="x'')', 'perfiles_foto_check');
select pg_temp.falla('select guardar_perfil(''Escríbeme al 300 123 4567'')', 'frase_con_contacto'); select pg_temp.falla('select guardar_perfil(''mira https://x.co'')', 'frase_con_contacto');
select pg_temp.falla('select quitar_foto(''siete'')', 'solo_admin');
select pg_temp.soy(1);
select pg_temp.igual(ver_perfil(' Siete ') - 'desde' - 'rango', '{"usuario":"siete","nivel":2,"color":4,"dias":0,"puntos":55,"frase":"Aprendo con calma","foto":"data:image/jpeg;base64,/9j/AAAA"}'::jsonb, 'otro miembro ve solo lo público');
select pg_temp.soy(7); select pg_temp.igual(mi_perfil()->>'codigo', mis_referidos()->>'codigo', 'su código sale en su perfil'); reset role; update invitados set enlace_apagado = true where correo = 'p7@x.co'; set role authenticated;
select pg_temp.igual(mi_perfil()->>'codigo', null, 'con el enlace apagado, no'); reset role; update invitados set enlace_apagado = false where correo = 'p7@x.co'; set role authenticated; select pg_temp.soy(1);
select pg_temp.igual(ver_perfil('nadie'), null, 'un perfil que no existe');
select quitar_foto('siete'); select pg_temp.igual(ver_perfil('siete')->>'foto', null, 'la admin quita una foto');
select pg_temp.igual(mi_perfil()->'practicas', '[]'::jsonb, 'nadie ve la práctica de otra persona');
reset role; create temp table ids as select array_agg(id order by id) a from practicas; grant select on ids to authenticated;
set role authenticated; select pg_temp.soy(1); select borrar_practica(a[1]) from ids;
select pg_temp.soy(7); select pg_temp.igual(jsonb_array_length(mi_perfil()->'practicas'), 3, 'nadie borra la práctica de otra persona');
select borrar_practica(a[1]) from ids; select pg_temp.igual(mi_perfil()->>'puntos', '55', 'quedan otras prácticas ese día');
select borrar_practica(a[2]), borrar_practica(a[3]) from ids; select pg_temp.igual(mi_perfil()->>'puntos', '45', 'sin práctica ese día, sin puntos');
reset role;
select pg_temp.igual((select string_agg(interno.nivel(p)::text, ',' order by p) from unnest(array[0,49,50,149,150,2249,2250,99999]) p), '1,1,2,2,3,9,10,10', 'límites de nivel');
update invitados set prueba_hasta = now() - interval '1 day' where correo = 'p7@x.co'; set role authenticated; select pg_temp.soy(1);
select pg_temp.igual(ver_perfil('siete'), null, 'sin acceso, su perfil no se ve'); select dar_acceso('p7@x.co');
select pg_temp.soy(7); select anotar_practica('EUR/USD', 'gano'); select borrar_mi_cuenta();
reset role; select pg_temp.igual((select count(*) from perfiles) + (select count(*) from puntos) + (select count(*) from practicas), 0::bigint, 'borrar la cuenta borra perfil, puntos y práctica');
\echo TODO BIEN
