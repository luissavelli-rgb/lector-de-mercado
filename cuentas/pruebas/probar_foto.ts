// Prueba la función leer-foto con una IA y una base simuladas. Uso: deno test --allow-net --allow-env --allow-read cuentas/pruebas/probar_foto.ts
import assert from "node:assert/strict";
import { crearLector } from "../funciones/leer-foto/lector.ts";
import { crearServicio } from "../funciones/leer-foto/servir.ts";

const JPEG = "/9j/4AAQSkZJRg==", BUENA = { es_grafico: true, mercado: "EUR/USD", mercado_escrito: "EUR/USD", otc: false, vela: "1 min", precio: 1.08, se_ve: ["Viene bajando."] };
const pedir = async () => ({ id: 7, quedan: 9 });
const post = (cuerpo: unknown, cab: Record<string, string> = { authorization: "Bearer x" }) =>
  new Request("http://x", { method: "POST", headers: cab, body: JSON.stringify(cuerpo) });
function ia(respuesta: unknown, status = 200) {          // simula la dirección de Anthropic
  const vistas: { cuerpo: any; beta: string | null }[] = [];
  const f = async (_: unknown, o: RequestInit) => {
    vistas.push({ cuerpo: JSON.parse(String(o.body)), beta: new Headers(o.headers).get("anthropic-beta") });
    return Response.json(respuesta, { status });
  };
  return { vistas, opciones: { fetch: f, maxRetries: 0 } };
}
const mensaje = (texto: string, fin = "end_turn") => ({ id: "m", type: "message", role: "assistant", model: "claude-opus-5-6", stop_reason: fin,
  content: texto ? [{ type: "text", text: texto }] : [], usage: { input_tokens: 1, output_tokens: 1 } });

Deno.test("lee la foto y dice cuántas quedan", async () => {
  const x = ia(mensaje(JSON.stringify(BUENA)));
  const r = await crearServicio({ leer: crearLector("k", "claude-opus-5-6", x.opciones), pedir, devolver: () => { throw new Error("no"); } })(post({ imagen: JPEG }));
  assert.equal(r.status, 200); assert.deepEqual(await r.json(), { lectura: BUENA, quedan: 9 });
  const { cuerpo, beta } = x.vistas[0];
  assert.equal(cuerpo.output_config.effort, "low"); assert.equal(cuerpo.output_config.format.type, "json_schema"); assert.equal(cuerpo.fallbacks, "default");
  assert.match(beta!, /server-side-fallback/); assert.equal(cuerpo.messages[0].content[0].source.data, JPEG);
});
Deno.test("Haiku va sin respaldo", async () => {
  const x = ia(mensaje(JSON.stringify(BUENA))); await crearLector("k", "claude-haiku-5-5", x.opciones)(JPEG);
  assert.equal(x.vistas[0].cuerpo.fallbacks, undefined);
});
Deno.test("rechaza lo que no es una foto, sin gastar", async () => {
  const s = crearServicio({ leer: () => { throw new Error("no"); }, pedir: () => { throw new Error("no debía pedir"); }, devolver: async () => {} });
  for (const c of [{}, { imagen: "hola" }, { imagen: 5 }, { imagen: "/9j/" + "A".repeat(2_000_001) }, null]) assert.ok([400, 413].includes((await s(post(c))).status));
  assert.equal((await s(post({ imagen: JPEG }, {}))).status, 401);
  assert.equal((await s(new Request("http://x", { method: "OPTIONS" }))).status, 204);
});
Deno.test("sin llave, sin cuenta y con límite", async () => {
  const con = (leer: any, m: string) => crearServicio({ leer, pedir: async () => { throw new Error(m); }, devolver: async () => {} })(post({ imagen: JPEG }));
  assert.deepEqual(await (await con(null, "")).json(), { error: "sin_llave" });
  assert.deepEqual(await (await con(async () => BUENA, "limite_persona")).json(), { error: "limite_persona" });
  assert.equal((await con(async () => BUENA, "permission denied for function pedir_foto")).status, 403);
});
Deno.test("si la IA falla se devuelve la foto; si respondió sin servir, no", async () => {
  const devueltas: number[] = [], devolver = async (n: number) => { devueltas.push(n); };
  const con = async (x: ReturnType<typeof ia>) => { const r = await crearServicio({ leer: crearLector("k", "claude-opus-5-6", x.opciones), pedir, devolver })(post({ imagen: JPEG })); assert.equal(r.status, 502); };
  await con(ia({ type: "error", error: { type: "api_error", message: "x" } }, 500)); assert.deepEqual(devueltas, [7]);
  await con(ia(mensaje("", "refusal"))); assert.deepEqual(devueltas, [7]);
});
