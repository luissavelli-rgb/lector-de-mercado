// Lo que hace la función, sin conectarse a nada por su cuenta: así se puede probar.
import type { Lectura } from "./lector.ts";

const CORS = {
  "Access-Control-Allow-Origin": "https://luissavelli-rgb.github.io",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const MAXIMO = 2_000_000;      // letras en base64: la app manda ~300.000

export type Partes = {
  leer: ((imagen: string) => Promise<Lectura>) | null;                         // null: falta la llave de Anthropic
  pedir: (autorizacion: string) => Promise<{ id: number; quedan: number }>;    // con la sesión de la persona
  devolver: (id: number) => Promise<void>;                                     // con la llave del servidor
};

export function crearServicio({ leer, pedir, devolver }: Partes) {
  const responder = (status: number, cuerpo: unknown) => Response.json(cuerpo, { status, headers: CORS });
  return async (req: Request): Promise<Response> => {
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
    if (req.method !== "POST") return responder(405, { error: "metodo" });
    const autorizacion = req.headers.get("authorization") ?? "";
    if (!autorizacion) return responder(401, { error: "sin_sesion" });
    if (!leer) return responder(503, { error: "sin_llave" });
    if (Number(req.headers.get("content-length") ?? 0) > MAXIMO + 1000) return responder(413, { error: "foto_mala" });
    let imagen: unknown;
    try { imagen = (await req.json())?.imagen; } catch { return responder(400, { error: "foto_mala" }); }
    if (typeof imagen !== "string" || imagen.length > MAXIMO || !/^\/9j\/[A-Za-z0-9+/]+={0,2}$/.test(imagen)) return responder(400, { error: "foto_mala" });

    let foto: { id: number; quedan: number };
    try { foto = await pedir(autorizacion); }
    catch (e) {
      const m = String((e as Error).message);
      if (/limite_(persona|total)/.test(m)) return responder(429, { error: m.match(/limite_(persona|total)/)![0] });
      console.error("pedir_foto:", m);
      return responder(403, { error: "sin_sesion" });
    }
    try { return responder(200, { lectura: await leer(imagen), quedan: foto.quedan }); }
    catch (e) {
      console.error("lectura:", String((e as Error).message).slice(0, 300));
      // Si la IA alcanzó a responder, ya se pagó: la foto cuenta. Si falló la conexión o la cuenta, no.
      if (!String((e as Error).message).startsWith("sin lectura")) await devolver(foto.id).catch((x) => console.error("devolver_foto:", x.message));
      return responder(502, { error: "ia" });
    }
  };
}
