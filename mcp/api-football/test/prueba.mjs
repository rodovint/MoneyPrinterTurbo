// Prueba local sin gastar consultas: KV en memoria y fetch falso de API-Football.
import worker from "../dist/index.js";
const kv = new Map();
const CACHE = { get: async (k, t) => (kv.has(k) ? (t === "json" ? JSON.parse(kv.get(k)) : kv.get(k)) : null), put: async (k, v) => kv.set(k, v) };
let llamadas = 0;
const realFetch = globalThis.fetch;
globalThis.fetch = async (url, init) => {
  if (!String(url).startsWith("https://v3.football.api-sports.io")) return realFetch(url, init);
  llamadas++;
  const u = new URL(url); const h = { "x-ratelimit-requests-remaining": String(100 - llamadas), "x-ratelimit-requests-limit": "100", "content-type": "application/json" };
  let response = [];
  if (u.pathname === "/teams") response = [{ team: { id: 451, name: "Boca Juniors", country: "Argentina", national: false, logo: "https://media.api-sports.io/football/teams/451.png" }, venue: { name: "La Bombonera", city: "Buenos Aires" } }];
  if (u.pathname === "/standings") response = [{ league: { standings: [[{ rank: 1, team: { id: 1, name: "Independiente del Valle", logo: "x" }, all: { played: 30, win: 20, draw: 5, lose: 5, goals: { for: 60, against: 25 } }, goalsDiff: 35, points: 65, group: "Serie A", form: "WWDLW" }]] } }];
  if (u.pathname === "/fixtures") response = [{ fixture: { id: 99, date: "2026-12-06T23:00:00+00:00", status: { short: "FT", elapsed: 90 }, venue: { name: "Gigante de Arroyito" } }, league: { name: "Liga Profesional", round: "Semifinal" }, teams: { home: { id: 437, name: "Rosario Central", logo: "a" }, away: { id: 451, name: "Boca Juniors", logo: "b" } }, goals: { home: 2, away: 0 }, score: { penalty: { home: null } },
    events: [{ time: { elapsed: 10 }, team: { name: "Rosario Central" }, type: "Goal", detail: "Penalty", player: { name: "Á. Di María" }, assist: {} }], statistics: [], lineups: [{ team: { name: "Boca Juniors" }, coach: { name: "R. Arruabarrena" }, formation: "4-4-2", startXI: [{ player: { number: 13, name: "E. Valencia" } }] }] }];
  return new Response(JSON.stringify({ errors: [], response }), { status: 200, headers: h });
};
const env = { API_FOOTBALL_KEY: "falsa", ACCESO: "clave123", CACHE };
const H = { "content-type": "application/json", accept: "application/json, text/event-stream" };
async function rpc(id, method, params) {
  const r = await worker.fetch(new Request("https://x.dev/mcp/clave123", { method: "POST", headers: { ...H, "mcp-protocol-version": "2025-06-18" }, body: JSON.stringify({ jsonrpc: "2.0", id, method, params }) }), env);
  const t = await r.text(); const m = t.match(/^data: (.*)$/m); return JSON.parse(m ? m[1] : t);
}
const ini = await rpc(1, "initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "prueba", version: "1" } });
console.log("init:", ini.result?.serverInfo, ini.error);
const lista = await rpc(2, "tools/list", {});
console.log("herramientas:", lista.result?.tools?.map((t) => t.name).join(", "), lista.error ?? "");
for (const [n, a] of [["futbol_buscar_equipo", { nombre: "Boca" }], ["futbol_buscar_equipo", { nombre: "Boca" }], ["futbol_tabla", { liga: "ligapro", temporada: 2026 }], ["futbol_partido_detalle", { id: 99 }], ["futbol_tabla", { liga: "inventada", temporada: 2026 }], ["futbol_cuota", {}]]) {
  const r = await rpc(3, "tools/call", { name: n, arguments: a });
  console.log(`\n# ${n}`, r.result?.isError ? "(error)" : "", "\n" + (r.result?.content?.[0]?.text ?? JSON.stringify(r.error)));
}
console.log("\nconsultas reales gastadas:", llamadas, "(la 2.ª búsqueda de Boca salió del caché)");
const no = await worker.fetch(new Request("https://x.dev/mcp/otra", { method: "POST" }), env);
console.log("sin clave de acceso ->", no.status);
