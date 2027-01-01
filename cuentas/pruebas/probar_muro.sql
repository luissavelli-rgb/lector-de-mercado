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
-- 👥 Comunidad. Personas: 1 administradora, 2 ana, 3 beto, 4 caro, 5 dani (sin invitación), 6 mentora
create function pg_temp.yo(n int) returns void language sql as $$ select set_config('request.jwt.claim.sub', '00000000-0000-0000-0000-0000000000a' || n, false) $$;
insert into auth.users select ('00000000-0000-0000-0000-0000000000a' || n)::uuid from generate_series(1, 6) n;
insert into auth.identities select ('00000000-0000-0000-0000-0000000000a' || n)::uuid, 'google', jsonb_build_object('email', 'm' || n || '@x.co', 'email_verified', true) from generate_series(1, 6) n;
insert into invitados (correo, nombre, usuario, es_admin) select 'm' || n || '@x.co', 'Nombre Real ' || n, (array['jefa','m.ana','m.beto','m.caro','','m.mentora'])[n], n = 1 from unnest(array[1,2,3,4,6]) n;
insert into consentimientos select id, (select valor from ajustes where clave = 'version_politica') from auth.users where id::text like '%0000a_' on conflict do nothing;
insert into perfiles (usuario, mentor) values ('00000000-0000-0000-0000-0000000000a6', true);
create table public.n (k text primary key, v bigint); grant all on public.n to authenticated;
create function pg_temp.id(k_de text) returns bigint language sql as $$ select v from public.n where k = k_de $$;
set role anon;
select pg_temp.falla('select muro()', 'permission denied'); select pg_temp.falla('select * from muro_posts', 'permission denied');
set role authenticated; select pg_temp.yo(5);
select pg_temp.falla('select ' || f, 'sin_invitacion') from unnest(array['muro()', 'muro_yo()', 'muro_post(1)', 'muro_caras(''{jefa}'')', 'muro_reglas()', 'muro_publicar(''comentario'', ''hola'')', 'muro_responder(1, ''hola'')', 'muro_revisar()', 'muro_reportar(''post'', 1, ''otra'')']) f;
select pg_temp.yo(2);
select pg_temp.falla('select * from ' || t, 'permission denied') from unnest(array['muro_posts', 'muro_respuestas', 'muro_reportes', 'muro_bloqueos', 'muro_utiles', 'muro_personas']) t;
select pg_temp.falla('select muro_por_avisar()', 'permission denied'); select pg_temp.falla('select muro_limpiar()', 'permission denied'); select pg_temp.falla('select interno.muro_cola(null)', 'permission denied');
select pg_temp.falla('select muro_publicar(''comentario'', ''hola'')', 'faltan_reglas');
select muro_reglas(); select pg_temp.yo(3); select muro_reglas(); select pg_temp.yo(4); select muro_reglas(); select pg_temp.yo(6); select muro_reglas(); select pg_temp.yo(1); select muro_reglas(); select pg_temp.yo(2);

-- textos: sin contactos, pero con precios
select pg_temp.falla(format('select muro_publicar(''comentario'', %L)', t), 'con_contacto') from unnest(array['Llámame 300 123 4567', 'al 3001234567', '+57 300 123 45 67', 'mira https://x.co', 'entra a miweb.com', 'ana@correo.co', 'wa.me/57300']) t;
select pg_temp.falla('select muro_publicar(''comentario'', ''  '')', 'sin_texto'); select pg_temp.falla('select muro_publicar(''operacion'', ''Entré tarde'')', 'falta_cuenta');
select pg_temp.falla('select muro_publicar(''otro'', ''x'')', 'muro_posts_tipo_check');

-- la primera la mira el equipo
insert into n select 'p1', (muro_publicar('operacion', 'EUR/USD entró a 1.08345 y salió a 1.08400. Oro 2.650, BTC 88.000.', 'demo', 'perdio', 'EUR/USD')->>'id')::bigint;
select pg_temp.igual(muro()->'posts'->0->>'estado', 'revision', 'su autora la ve en revisión');
select pg_temp.yo(3); select pg_temp.igual(jsonb_array_length(muro()->'posts'), 0, 'los demás todavía no la ven'); select pg_temp.igual(muro_post(pg_temp.id('p1')), null, 'ni por su dirección');
select pg_temp.falla('select muro_responder(pg_temp.id(''p1''), ''hola'')', 'no_existe'); select pg_temp.falla('select muro_revisar()', 'solo_equipo'); select pg_temp.falla('select muro_decidir(''post'', 1, ''mostrar'')', 'solo_equipo');
reset role; select pg_temp.igual(muro_por_avisar(true), 1, 'avisa que hay una por revisar'); select pg_temp.igual(muro_por_avisar(), 0, 'y solo una vez'); set role authenticated;
select pg_temp.yo(6); select pg_temp.igual(muro_revisar()->0->>'porque', 'primera', 'la mentora la ve en su lista'); select muro_decidir('post', pg_temp.id('p1'), 'mostrar');
select pg_temp.falla('select muro_fijar(pg_temp.id(''p1''), true)', 'solo_admin'); select pg_temp.falla('select muro_sacar(''m.beto'')', 'solo_admin'); select pg_temp.falla('select muro_borrar(''post'', pg_temp.id(''p1''))', 'no_existe');
select pg_temp.yo(3); select pg_temp.igual(jsonb_array_length(muro()->'posts'), 1, 'aprobada, la ven todos');
select pg_temp.igual((muro()->'posts'->0->'autor') - 'rango', '{"usuario":"m.ana","cara":null,"equipo":false}'::jsonb, 'del autor solo sale lo público');
select pg_temp.igual(muro()::text ~ 'Nombre Real|@x\.co|00000000-', false, 'ni nombre, ni correo, ni número interno');

-- pregunta, respuestas, elegida y Me sirvió
select pg_temp.yo(2); insert into n select 'p2', (muro_publicar('pregunta', '¿Por qué se cancela?')->>'id')::bigint; select pg_temp.igual(muro_post(pg_temp.id('p2'))->>'estado', 'visible', 'la segunda sale de una vez');
select pg_temp.igual(muro_publicar('comentario', 'Escríbeme y duplicas tu dinero')->>'motivo', 'palabras', 'una frase de estafa espera al equipo');
select pg_temp.igual((select bool_or(interno) from (select muro_publicar('comentario', t)->>'motivo' = 'palabras' interno from unnest(array['Manejo mi cuenta demo con calma y espero', 'Hoy no hubo señal']) t) x), true, 'prudente: cuenta manejada también espera');
select pg_temp.yo(3); insert into n select 'r1', (muro_responder(pg_temp.id('p2'), 'No llegó al punto de entrada')->>'id')::bigint; insert into n select 'r2', (muro_responder(pg_temp.id('p2'), 'A mí también')->>'id')::bigint;
select pg_temp.falla('select muro_util(''respuesta'', pg_temp.id(''r1''), true)', 'es_tuya'); select pg_temp.falla('select muro_elegir(pg_temp.id(''r2''))', 'es_tuya');
select pg_temp.yo(4); select pg_temp.falla('select muro_elegir(pg_temp.id(''r1''))', 'no_existe'); select muro_util('respuesta', pg_temp.id('r1'), true), muro_util('respuesta', pg_temp.id('r1'), true);
select pg_temp.yo(2); select pg_temp.igual(muro_yo()->>'nuevas', '2', 'dos respuestas nuevas'); select pg_temp.igual(muro('mias')->'posts'->3->>'nuevas', '2', 'y en cuál publicación');
select muro_visto(); select pg_temp.igual(muro_yo()->>'nuevas', '0', 'vistas');
select pg_temp.igual(muro_util('respuesta', pg_temp.id('r1'), true), 2, 'dos personas'); select muro_elegir(pg_temp.id('r1')); select pg_temp.igual(muro_post(pg_temp.id('p2'))->'elegida'->>'texto', 'No llegó al punto de entrada', 'elegida');
reset role; select pg_temp.igual((select sum(puntos) from puntos where usuario::text like '%a3' and motivo = 'ayudar'), 5::bigint, 'ayudar suma una vez por respuesta'); set role authenticated;
select pg_temp.yo(3); insert into n select 'x' || g, (muro_responder(pg_temp.id('p2'), 'Otra ' || g)->>'id')::bigint from generate_series(1, 4) g;
select pg_temp.yo(4); select muro_util('respuesta', v, true) from n where k like 'x%';
reset role; select pg_temp.igual((select sum(puntos) from puntos where usuario::text like '%a3' and motivo = 'ayudar'), 15::bigint, 'de la misma persona, máximo tres al día'); set role authenticated;
select pg_temp.yo(4); select muro_util('post', pg_temp.id('p1'), true); select pg_temp.igual(muro_util('post', pg_temp.id('p1'), false), 0, 'se puede quitar');

-- filtros y perfil
select pg_temp.igual(jsonb_array_length(muro('pregunta')->'posts'), 1, 'solo preguntas'); select pg_temp.igual(jsonb_array_length(muro('todo', null, 'm.ana')->'posts'), 3, 'las de una persona, sin las que están en revisión');
select pg_temp.igual(jsonb_array_length(muro('todo', pg_temp.id('p2'))->'posts'), 1, 'cargar más'); select pg_temp.igual(jsonb_array_length(muro('todo', null, 'nadie')->'posts'), 0, 'persona que no existe');

-- reportes
select muro_reportar('post', pg_temp.id('p1'), 'promete'), muro_reportar('post', pg_temp.id('p1'), 'promete'); select pg_temp.falla('select muro_reportar(''post'', pg_temp.id(''p1''), ''x'')', 'motivo_check');
select pg_temp.yo(3); select pg_temp.igual(muro_post(pg_temp.id('p1'))->>'estado', 'visible', 'la misma persona no cuenta dos veces'); select muro_reportar('post', pg_temp.id('p1'), 'dinero');
select pg_temp.igual(muro_post(pg_temp.id('p1')), null, 'dos reportes la ocultan');
select pg_temp.yo(1); select pg_temp.igual((select x->'reportes' from jsonb_array_elements(muro_revisar()) x where x->>'porque' = 'reportes'), '{"dinero":1,"promete":1}'::jsonb, 'el equipo ve los motivos, no quién reportó');
select muro_decidir('post', pg_temp.id('p1'), 'mostrar'); select pg_temp.yo(3); select pg_temp.igual(muro_post(pg_temp.id('p1'))->>'estado', 'visible', 'el equipo la devuelve');
select pg_temp.yo(1); insert into n select 'p3', (muro_publicar('comentario', 'Bienvenidos. Nunca pedimos dinero por WhatsApp')->>'id')::bigint; select pg_temp.igual(muro_post(pg_temp.id('p3'))->>'estado', 'visible', 'lo del equipo no espera'); select muro_fijar(pg_temp.id('p3'), true);
select pg_temp.yo(3); select pg_temp.igual(muro()->'posts'->0->>'id', pg_temp.id('p3')::text, 'la fijada va primero'); select pg_temp.igual((select count(*) from jsonb_array_elements(muro()->'posts') x where x->>'id' = pg_temp.id('p3')::text), 1::bigint, 'y sale una vez');
select pg_temp.yo(6); select pg_temp.falla('select muro_decidir(''post'', pg_temp.id(''p3''), ''ocultar'')', 'solo_admin');

-- bloqueos
select pg_temp.yo(4); select muro_bloquear('m.ana', true); select pg_temp.falla('select muro_bloquear(''jefa'', true)', 'es_equipo'); select pg_temp.igual(muro_bloqueados(), '["m.ana"]'::jsonb, 'lista de bloqueados');
select pg_temp.igual(jsonb_array_length(muro()->'posts'), 1, 'no ve lo de Ana'); select pg_temp.yo(2); select pg_temp.yo(4); select pg_temp.falla('select muro_responder(pg_temp.id(''p2''), ''hola'')', 'no_existe');
select muro_bloquear('m.ana', false); insert into n select 'r5', (muro_responder(pg_temp.id('p2'), 'Gracias')->>'id')::bigint; select muro_bloquear('m.ana', true);
select pg_temp.yo(2); select pg_temp.igual(muro_post(pg_temp.id('p2'))->'lista' @> jsonb_build_array(jsonb_build_object('id', pg_temp.id('r5'))), false, 'ni Ana ve lo suyo'); select pg_temp.yo(4); select muro_bloquear('m.ana', false);

-- fotos
select pg_temp.yo(5); select pg_temp.falla('insert into storage.objects (bucket_id, name, owner_id) values (''muro'', ''11111111-1111-1111-1111-111111111111.jpg'', ''x'')', 'row-level security');
select pg_temp.yo(3); select pg_temp.falla('insert into storage.objects (bucket_id, name, owner_id) values (''muro'', ''../x.html'', ''x'')', 'row-level security');
insert into storage.objects (bucket_id, name, owner_id, created_at) values ('muro', '11111111-1111-1111-1111-111111111111.jpg', auth.uid()::text, now() - interval '2 hours'), ('muro', '22222222-2222-2222-2222-222222222222.jpg', auth.uid()::text, now() - interval '2 hours');
select pg_temp.yo(4); select pg_temp.falla('select muro_publicar(''comentario'', ''mía'', null, null, '''', ''11111111-1111-1111-1111-111111111111.jpg'')', 'sin_foto');
select pg_temp.yo(3); insert into n select 'p4', (muro_publicar('comentario', 'Mi gráfica', null, null, '', '11111111-1111-1111-1111-111111111111.jpg')->>'id')::bigint;
select pg_temp.yo(4); select pg_temp.igual((select count(*) from storage.objects), 0::bigint, 'la foto en revisión no se ve'); select pg_temp.yo(6); select pg_temp.igual((select count(*) from storage.objects), 1::bigint, 'el equipo sí'); select muro_decidir('post', pg_temp.id('p4'), 'mostrar');
select pg_temp.yo(4); select pg_temp.igual((select count(*) from storage.objects), 1::bigint, 'aprobada, sí'); select pg_temp.yo(5); select pg_temp.igual((select count(*) from storage.objects), 0::bigint, 'sin cuenta, nunca');
with b as (delete from storage.objects returning 1) select pg_temp.igual((select count(*) from b), 0::bigint, 'nadie borra archivos');
reset role; select pg_temp.igual(muro_limpiar(), '["22222222-2222-2222-2222-222222222222.jpg"]'::jsonb, 'sobra solo la que nadie usa'); set role authenticated;

-- prueba terminada, sacar y borrar cuenta
reset role; update invitados set prueba_hasta = now() - interval '1 day' where correo = 'm3@x.co'; set role authenticated;
select pg_temp.yo(4); select pg_temp.igual(muro_post(pg_temp.id('p4'))->'autor', '{"usuario":null}'::jsonb, 'sin acceso, queda lo que escribió sin su nombre'); select pg_temp.yo(3); select pg_temp.falla('select muro()', 'sin_invitacion');
select pg_temp.yo(1); select muro_sacar('m.beto'); select pg_temp.falla('select muro_sacar(''jefa'')', 'no_existe'); select pg_temp.yo(4); select pg_temp.igual(muro_post(pg_temp.id('p4')), null, 'al que sacan no se le ve nada'); select pg_temp.igual((select count(*) from storage.objects), 0::bigint, 'ni sus fotos');
select pg_temp.falla('select muro_borrar(''post'', pg_temp.id(''p1''))', 'no_existe'); select pg_temp.yo(2); select muro_borrar('post', pg_temp.id('p1')); select borrar_mi_cuenta();
reset role; select pg_temp.igual((select count(*) from muro_posts where usuario::text like '%a2'), 0::bigint, 'borrar la cuenta borra lo publicado');
select pg_temp.igual((select count(*) from muro_respuestas where post = pg_temp.id('p2')), 0::bigint, 'y las respuestas que tenía');
-- la publicación diaria de la app (al final quedan solo ella y lo de siempre)
set role authenticated; select pg_temp.yo(4); select pg_temp.falla('select muro_app(''2027-02-01'')', 'permission denied');
reset role; set role service_role; select pg_temp.igual(muro_app('2027-02-01'), true, 'falta la de hoy'); select pg_temp.igual(muro_app('2027-02-01', 'comentario', 'Mira esta lección', 'leccion-4'), true, 'la app publica'); select pg_temp.igual(muro_app('2027-02-01'), false, 'ya no falta');
select pg_temp.igual(muro_app('2027-02-01', 'comentario', 'Otra vez'), false, 'nunca dos el mismo día'); select pg_temp.falla('select muro_app(''2027-02-02'', ''comentario'', ''x'', ''https://x.co'')', 'enlace_check'); select pg_temp.igual(muro_app('2027-02-02'), true, 'si falla, ese día sigue pendiente');
reset role; insert into n select 'app', id from muro_posts where usuario is null; set role authenticated;
select pg_temp.yo(4); select pg_temp.igual(muro()->'posts' @> jsonb_build_array(jsonb_build_object('id', pg_temp.id('app'), 'mio', false, 'enlace', 'leccion-4', 'autor', '{"usuario":null,"app":true,"equipo":true}'::jsonb)), true, 'todos la ven, firmada por la app');
select pg_temp.igual(muro_util('post', pg_temp.id('app'), true), 1, 'se puede marcar Me sirvió'); select pg_temp.igual(muro_responder(pg_temp.id('app'), 'Gracias')->>'estado', 'visible', 'y responder'); select pg_temp.falla('select muro_borrar(''post'', pg_temp.id(''app''))', 'no_existe');
select muro_reportar('post', pg_temp.id('app'), 'otra'); select pg_temp.yo(6); select muro_reportar('post', pg_temp.id('app'), 'otra'); select pg_temp.igual(muro_post(pg_temp.id('app'))->>'estado', 'visible', 'los reportes no la ocultan solos');
select pg_temp.igual(muro_revisar() @> jsonb_build_array(jsonb_build_object('item', jsonb_build_object('id', pg_temp.id('app')))), true, 'pero el equipo los ve'); select pg_temp.falla('select muro_decidir(''post'', pg_temp.id(''app''), ''ocultar'')', 'solo_admin');
select pg_temp.yo(1); select muro_decidir('post', pg_temp.id('app'), 'ocultar'); select pg_temp.yo(4); select pg_temp.igual(muro_post(pg_temp.id('app')), null, 'la administración sí la oculta'); select pg_temp.yo(1); select muro_borrar('post', pg_temp.id('app'));
reset role; select pg_temp.igual(muro_app('2027-02-01'), false, 'borrada, no vuelve a salir');
\echo COMUNIDAD BIEN
