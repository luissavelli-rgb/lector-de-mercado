// 📷 Análisis en vivo: función de Supabase (Edge Function) que lee la foto de un gráfico.
// Secretos: ANTHROPIC_API_KEY (obligatorio) y MODELO_FOTO (opcional; por defecto claude-opus-5-6).
// La foto no se guarda ni se escribe en los registros.
import { createClient } from "npm:@supabase/supabase-js@2.121.0";
import { crearLector } from "./lector.ts";
import { crearServicio } from "./servir.ts";

const llaves = (nombre: string, vieja: string) => {
  try { return JSON.parse(Deno.env.get(nombre) ?? "").default as string; } catch { return Deno.env.get(vieja)!; }
};
const url = Deno.env.get("SUPABASE_URL")!, anthropic = Deno.env.get("ANTHROPIC_API_KEY");
const publica = llaves("SUPABASE_PUBLISHABLE_KEYS", "SUPABASE_ANON_KEY"), secreta = llaves("SUPABASE_SECRET_KEYS", "SUPABASE_SERVICE_ROLE_KEY");
const sinSesion = { auth: { persistSession: false, autoRefreshToken: false } };

Deno.serve(crearServicio({
  leer: anthropic ? crearLector(anthropic, Deno.env.get("MODELO_FOTO") || "claude-opus-5-6") : null,
  pedir: async (autorizacion) => {
    const { data, error } = await createClient(url, publica, { ...sinSesion, global: { headers: { Authorization: autorizacion } } }).rpc("pedir_foto");
    if (error) throw new Error(error.message);
    return data;
  },
  devolver: async (id) => {
    const { error } = await createClient(url, secreta, sinSesion).rpc("devolver_foto", { foto: id });
    if (error) throw new Error(error.message);
  },
}));
