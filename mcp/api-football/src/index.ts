// Conector MCP de API-Football para Guineo Comunicaciones (Cloudflare Worker, sin estado).
// La clave va como secret API_FOOTBALL_KEY; la URL lleva una clave de acceso propia (secret ACCESO)
// para que nadie más gaste las 100 consultas diarias.
import { McpServer, createMcpHandler } from "@modelcontextprotocol/server";
import { z } from "zod";

export interface Env {
  API_FOOTBALL_KEY: string;
  ACCESO: string;
  CACHE: KVNamespace;
}

const BASE = "https://v3.football.api-sports.io";
const MIN = 60, HORA = 3600, DIA = 86400;
const RESERVA = 15; // con menos de esto, se responde desde el caché

// Ligas frecuentes (IDs de API-Football). Las demás se buscan con futbol_buscar_liga.
const LIGAS: Record<string, number> = {
  "ligapro": 242, "liga pro": 242, "ecuador": 242, "serie a ecuador": 242,
  "premier": 39, "premier league": 39, "laliga": 140, "la liga": 140,
  "serie a": 135, "italia": 135, "bundesliga": 78, "ligue 1": 61, "eredivisie": 88,
  "argentina": 128, "liga profesional": 128, "brasileirao": 71, "brasil": 71,
  "libertadores": 13, "sudamericana": 11, "champions": 2, "europa league": 3,
  "mls": 253, "liga mx": 262, "mundial": 1, "eliminatorias": 34,
};

type Res = { data: any; aviso?: string };

class ErrorUtil extends Error {}

function liga(v: string | number): number {
  if (typeof v === "number") return v;
  const n = Number(v);
  if (!Number.isNaN(n)) return n;
  const id = LIGAS[v.trim().toLowerCase()];
  if (!id) throw new ErrorUtil(`No conozco la liga "${v}". Usa futbol_buscar_liga para sacar su ID.`);
  return id;
}

async function api(env: Env, ruta: string, params: Record<string, unknown>, ttl: number): Promise<Res> {
  const q = new URLSearchParams();
  for (const [k, v] of Object.entries(params).sort()) if (v !== undefined && v !== "" && v !== null) q.set(k, String(v));
  const clave = `${ruta}?${q}`;
  const guardado = (await env.CACHE.get(clave, "json")) as { t: number; data: any } | null;
  const ahora = Date.now() / 1000;
  if (guardado && ahora - guardado.t < ttl) return { data: guardado.data };

  const cuota = (await env.CACHE.get("cuota", "json")) as { quedan: number; t: number } | null;
  const mismoDia = cuota && new Date(cuota.t * 1000).toISOString().slice(0, 10) === new Date().toISOString().slice(0, 10);
  if (mismoDia && cuota!.quedan < RESERVA) {
    if (guardado) return { data: guardado.data, aviso: `Quedan ${cuota!.quedan} consultas hoy: dato del caché de hace ${Math.round((ahora - guardado.t) / 60)} min, puede estar viejo.` };
    throw new ErrorUtil(`Quedan solo ${cuota!.quedan} consultas hoy y este dato no está en caché. La cuota se reinicia a las 19:00 hora de Ecuador.`);
  }
  if (!env.API_FOOTBALL_KEY) throw new ErrorUtil("Falta el secret API_FOOTBALL_KEY en Cloudflare (wrangler secret put API_FOOTBALL_KEY).");

  const r = await fetch(`${BASE}${clave}`, { headers: { "x-apisports-key": env.API_FOOTBALL_KEY } });
  const quedan = Number(r.headers.get("x-ratelimit-requests-remaining"));
  if (!Number.isNaN(quedan) && r.headers.has("x-ratelimit-requests-remaining"))
    await env.CACHE.put("cuota", JSON.stringify({ quedan, limite: Number(r.headers.get("x-ratelimit-requests-limit")), t: ahora }));
  if (r.status === 429) {
    if (guardado) return { data: guardado.data, aviso: "Límite por minuto alcanzado: dato del caché." };
    throw new ErrorUtil("Demasiadas consultas en este minuto. Espera un minuto y vuelve a intentar.");
  }
  if (!r.ok) throw new ErrorUtil(`API-Football respondió ${r.status}. Revisa la clave o intenta más tarde.`);
  const j: any = await r.json();
  const errs = j.errors && (Array.isArray(j.errors) ? j.errors : Object.values(j.errors));
  if (errs && errs.length) {
    const txt = errs.join(" · ");
    if (/request limit|reached the request/i.test(txt)) {
      if (guardado) return { data: guardado.data, aviso: "Se acabó la cuota diaria: dato del caché. Se reinicia a las 19:00 hora de Ecuador." };
      throw new ErrorUtil("Se acabó la cuota diaria de API-Football. Se reinicia a las 19:00 hora de Ecuador.");
    }
    throw new ErrorUtil(`API-Football: ${txt}`);
  }
  await env.CACHE.put(clave, JSON.stringify({ t: ahora, data: j.response }), { expirationTtl: 30 * DIA });
  return { data: j.response };
}

function salida(texto: string, datos: unknown, aviso?: string) {
  return {
    content: [{ type: "text" as const, text: (aviso ? `⚠️ ${aviso}\n` : "") + texto }],
    structuredContent: { resultado: datos, ...(aviso ? { aviso } : {}) },
  };
}

function fallo(e: unknown) {
  const msg = e instanceof ErrorUtil ? e.message : `Error inesperado: ${(e as Error)?.message ?? e}`;
  return { content: [{ type: "text" as const, text: msg }], isError: true };
}

const HINT = { readOnlyHint: true, openWorldHint: true, idempotentHint: true, destructiveHint: false };

function partidoCorto(f: any) {
  return {
    id: f.fixture.id,
    fecha: f.fixture.date,
    estado: f.fixture.status?.short,
    minuto: f.fixture.status?.elapsed,
    liga: f.league?.name,
    ronda: f.league?.round,
    estadio: f.fixture.venue?.name,
    local: { id: f.teams.home.id, nombre: f.teams.home.name, escudo: f.teams.home.logo, goles: f.goals.home },
    visita: { id: f.teams.away.id, nombre: f.teams.away.name, escudo: f.teams.away.logo, goles: f.goals.away },
    penales: f.score?.penalty?.home != null ? [f.score.penalty.home, f.score.penalty.away] : undefined,
  };
}

function hoyEc(d: string) {
  return new Date(d).toLocaleString("es-EC", { timeZone: "America/Guayaquil", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
}

function crearServidor(env: Env) {
  const s = new McpServer({ name: "api-football-guineo", version: "1.0.0" });

  s.registerTool("futbol_buscar_liga", {
    title: "Buscar liga",
    description: "Busca ligas por país (en inglés, ej. 'Ecuador', 'Argentina', 'England') y opcionalmente por nombre. Devuelve el ID y la temporada actual. Úsala antes de pedir tabla o partidos de una liga que no conoces.",
    inputSchema: z.object({ pais: z.string().describe("País en inglés, ej. Ecuador"), nombre: z.string().optional() }),
    annotations: HINT,
  }, async ({ pais, nombre }) => {
    try {
      const r = await api(env, "/leagues", { country: pais, search: nombre }, 30 * DIA);
      const ls = r.data.map((x: any) => ({ id: x.league.id, nombre: x.league.name, tipo: x.league.type,
        temporada_actual: x.seasons?.find((t: any) => t.current)?.year, logo: x.league.logo }));
      return salida(ls.map((l: any) => `${l.id} · ${l.nombre} (${l.tipo}) · temporada ${l.temporada_actual}`).join("\n") || "Sin resultados.", ls, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_buscar_equipo", {
    title: "Buscar equipo",
    description: "Busca un equipo o selección por nombre (mínimo 3 letras) y devuelve su ID, país, estadio y la URL de su escudo (para los gráficos con los dos escudos).",
    inputSchema: z.object({ nombre: z.string().min(3), pais: z.string().optional().describe("País en inglés para desambiguar, ej. Czech-Republic") }),
    annotations: HINT,
  }, async ({ nombre, pais }) => {
    try {
      const r = await api(env, "/teams", { search: nombre, country: pais }, 30 * DIA);
      const es = r.data.slice(0, 10).map((x: any) => ({ id: x.team.id, nombre: x.team.name, pais: x.team.country,
        seleccion: x.team.national, escudo: x.team.logo, estadio: x.venue?.name, ciudad: x.venue?.city }));
      return salida(es.map((t: any) => `${t.id} · ${t.nombre} (${t.pais}) · ${t.estadio ?? "-"} · escudo: ${t.escudo}`).join("\n") || "Sin resultados.", es, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_tabla", {
    title: "Tabla de posiciones",
    description: "Tabla de posiciones de una liga. 'liga' acepta el ID o un nombre conocido (ligapro, premier, laliga, serie a, argentina, libertadores...). 'temporada' es el año de inicio (ej. 2026).",
    inputSchema: z.object({ liga: z.union([z.string(), z.number()]), temporada: z.number().int() }),
    annotations: HINT,
  }, async ({ liga: l, temporada }) => {
    try {
      const r = await api(env, "/standings", { league: liga(l), season: temporada }, 6 * HORA);
      const grupos = (r.data[0]?.league?.standings ?? []) as any[][];
      const tabla = grupos.map((g) => g.map((x: any) => ({ pos: x.rank, equipo: x.team.name, id: x.team.id, escudo: x.team.logo,
        pj: x.all.played, g: x.all.win, e: x.all.draw, p: x.all.lose, gf: x.all.goals.for, gc: x.all.goals.against, dif: x.goalsDiff, pts: x.points, grupo: x.group, forma: x.form })));
      const txt = tabla.map((g) => (g[0]?.grupo ? `${g[0].grupo}\n` : "") + g.map((x) => `${x.pos}. ${x.equipo} ${x.pts} pts (${x.pj} PJ, ${x.dif >= 0 ? "+" : ""}${x.dif})`).join("\n")).join("\n\n");
      return salida(txt || "No hay tabla para esa liga y temporada.", tabla, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_partidos", {
    title: "Partidos y resultados",
    description: "Resultados y partidos por venir. Combina: equipo (ID) con proximos/ultimos; o liga+temporada con fecha o desde/hasta (AAAA-MM-DD); o en_vivo=true. Horas en Ecuador.",
    inputSchema: z.object({
      liga: z.union([z.string(), z.number()]).optional(),
      temporada: z.number().int().optional(),
      equipo: z.number().int().optional().describe("ID del equipo (sácalo con futbol_buscar_equipo)"),
      fecha: z.string().optional(), desde: z.string().optional(), hasta: z.string().optional(),
      proximos: z.number().int().min(1).max(10).optional(), ultimos: z.number().int().min(1).max(10).optional(),
      en_vivo: z.boolean().optional(),
    }),
    annotations: HINT,
  }, async (a) => {
    try {
      const p: Record<string, unknown> = { team: a.equipo, date: a.fecha, from: a.desde, to: a.hasta, next: a.proximos, last: a.ultimos };
      if (a.liga !== undefined) p.league = liga(a.liga);
      if (a.temporada) p.season = a.temporada;
      if (a.en_vivo) p.live = p.league ? String(p.league) : "all";
      if (p.league && !p.season && !a.en_vivo && !p.next && !p.last) throw new ErrorUtil("Con 'liga' también pasa 'temporada' (ej. 2026).");
      if (Object.values(p).every((v) => v === undefined)) throw new ErrorUtil("Pasa al menos equipo, liga+temporada, fecha o en_vivo.");
      const ttl = a.en_vivo ? MIN : a.ultimos ? 6 * HORA : HORA;
      const r = await api(env, "/fixtures", p, ttl);
      const ps = r.data.slice(0, 40).map(partidoCorto);
      const txt = ps.map((x: any) => `${hoyEc(x.fecha)} · ${x.local.nombre} ${x.local.goles ?? ""}-${x.visita.goles ?? ""} ${x.visita.nombre} · ${x.estado}${x.minuto && x.estado !== "FT" ? ` ${x.minuto}'` : ""} · ${x.liga} (id ${x.id})`).join("\n");
      return salida(txt || "No hay partidos con esos filtros.", ps, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_partido_detalle", {
    title: "Detalle de un partido",
    description: "Goles con minuto y autor, tarjetas, cambios, estadísticas y alineaciones de un partido (1 sola consulta). El ID sale de futbol_partidos.",
    inputSchema: z.object({ id: z.number().int(), alineaciones: z.boolean().optional().describe("Incluir titulares y DT (por defecto sí)") }),
    annotations: HINT,
  }, async ({ id, alineaciones }) => {
    try {
      let r = await api(env, "/fixtures", { id }, 30 * DIA);
      let f = r.data[0];
      if (!f) throw new ErrorUtil("No encontré ese partido. Revisa el ID con futbol_partidos.");
      if (!["FT", "AET", "PEN", "CANC", "AWD", "WO"].includes(f.fixture.status.short)) {
        r = await api(env, "/fixtures", { id, _: "vivo" }, MIN); // partido sin terminar: caché corto
        f = r.data[0] ?? f;
      }
      const ev = (f.events ?? []).map((e: any) => ({ min: e.time.elapsed + (e.time.extra ? `+${e.time.extra}` : ""), equipo: e.team.name, tipo: e.type, detalle: e.detail, jugador: e.player?.name, asistencia: e.assist?.name }));
      const est = (f.statistics ?? []).map((s: any) => ({ equipo: s.team.name, datos: Object.fromEntries(s.statistics.map((x: any) => [x.type, x.value])) }));
      const ali = alineaciones === false ? undefined : (f.lineups ?? []).map((l: any) => ({ equipo: l.team.name, dt: l.coach?.name, esquema: l.formation, titulares: l.startXI.map((p: any) => `${p.player.number} ${p.player.name}`) }));
      const base = partidoCorto(f);
      const goles = ev.filter((e: any) => e.tipo === "Goal").map((e: any) => `${e.min}' ${e.jugador}${e.detalle === "Penalty" ? " (p)" : e.detalle === "Own Goal" ? " (en contra)" : ""}${e.asistencia ? ` [asist. ${e.asistencia}]` : ""} · ${e.equipo}`);
      const rojas = ev.filter((e: any) => e.tipo === "Card" && /Red/.test(e.detalle)).map((e: any) => `${e.min}' roja ${e.jugador} · ${e.equipo}`);
      const txt = [`${base.local.nombre} ${base.local.goles}-${base.visita.goles} ${base.visita.nombre} · ${base.estado} · ${base.liga} ${base.ronda ?? ""} · ${base.estadio ?? ""}`,
        goles.length ? `Goles: ${goles.join(" | ")}` : "Sin goles", rojas.length ? `Rojas: ${rojas.join(" | ")}` : "",
        ...(ali ?? []).map((l: any) => `${l.equipo} (${l.esquema}, DT ${l.dt}): ${l.titulares.join(", ")}`)].filter(Boolean).join("\n");
      return salida(txt, { ...base, eventos: ev, estadisticas: est, alineaciones: ali }, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_plantel", {
    title: "Plantel de un equipo",
    description: "Plantel actual de un equipo (nombre, número, posición, edad, foto). El ID sale de futbol_buscar_equipo.",
    inputSchema: z.object({ equipo: z.number().int() }),
    annotations: HINT,
  }, async ({ equipo }) => {
    try {
      const r = await api(env, "/players/squads", { team: equipo }, 7 * DIA);
      const ps = (r.data[0]?.players ?? []).map((p: any) => ({ id: p.id, nombre: p.name, numero: p.number, posicion: p.position, edad: p.age, foto: p.photo }));
      return salida(`${r.data[0]?.team?.name ?? ""}: ` + ps.map((p: any) => `${p.numero ?? "-"} ${p.nombre} (${p.posicion})`).join(", "), ps, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_jugador", {
    title: "Datos de un jugador",
    description: "Estadísticas de un jugador en una temporada (partidos, goles, asistencias, minutos, tarjetas) por competición. Busca por apellido junto con 'equipo' (ID) o 'liga'.",
    inputSchema: z.object({
      nombre: z.string().min(4).describe("Apellido, ej. Valencia"),
      temporada: z.number().int(),
      equipo: z.number().int().optional(), liga: z.union([z.string(), z.number()]).optional(),
    }),
    annotations: HINT,
  }, async (a) => {
    try {
      if (a.equipo === undefined && a.liga === undefined) throw new ErrorUtil("API-Football pide 'equipo' (ID) o 'liga' para buscar jugadores.");
      const r = await api(env, "/players", { search: a.nombre, season: a.temporada, team: a.equipo, league: a.liga !== undefined ? liga(a.liga) : undefined }, 7 * DIA);
      const js = r.data.slice(0, 5).map((x: any) => ({ id: x.player.id, nombre: x.player.name, edad: x.player.age, nacionalidad: x.player.nationality, foto: x.player.photo,
        competiciones: x.statistics.map((s: any) => ({ equipo: s.team.name, liga: s.league.name, pj: s.games.appearences, min: s.games.minutes, goles: s.goals.total, asist: s.goals.assists, amarillas: s.cards.yellow, rojas: s.cards.red })) }));
      const txt = js.map((j: any) => `${j.nombre} (${j.nacionalidad}, ${j.edad})\n` + j.competiciones.map((c: any) => `  ${c.equipo} · ${c.liga}: ${c.pj ?? 0} PJ, ${c.goles ?? 0} G, ${c.asist ?? 0} A, ${c.min ?? 0} min`).join("\n")).join("\n");
      return salida(txt || "Sin resultados.", js, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_goleadores", {
    title: "Tabla de goleadores",
    description: "Goleadores de una liga y temporada (top 20).",
    inputSchema: z.object({ liga: z.union([z.string(), z.number()]), temporada: z.number().int() }),
    annotations: HINT,
  }, async ({ liga: l, temporada }) => {
    try {
      const r = await api(env, "/players/topscorers", { league: liga(l), season: temporada }, 6 * HORA);
      const gs = r.data.slice(0, 20).map((x: any, i: number) => ({ pos: i + 1, nombre: x.player.name, nacionalidad: x.player.nationality, equipo: x.statistics[0]?.team?.name, goles: x.statistics[0]?.goals?.total, asist: x.statistics[0]?.goals?.assists, pj: x.statistics[0]?.games?.appearences }));
      return salida(gs.map((g: any) => `${g.pos}. ${g.nombre} (${g.equipo}) ${g.goles} goles`).join("\n") || "Sin datos.", gs, r.aviso);
    } catch (e) { return fallo(e); }
  });

  s.registerTool("futbol_cuota", {
    title: "Consultas que quedan hoy",
    description: "Cuántas consultas a API-Football quedan hoy (no gasta ninguna).",
    inputSchema: z.object({}),
    annotations: HINT,
  }, async () => {
    const c = (await env.CACHE.get("cuota", "json")) as { quedan: number; limite: number; t: number } | null;
    if (!c) return salida("Todavía no hay consultas registradas hoy (plan gratis: 100 al día, se reinicia a las 19:00 de Ecuador).", null);
    return salida(`Quedan ${c.quedan} de ${c.limite} consultas (dato de ${hoyEc(new Date(c.t * 1000).toISOString())}). Se reinicia a las 19:00 hora de Ecuador.`, c);
  });

  return s;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname === "/" ) return new Response("Conector MCP de API-Football (Guineo Comunicaciones). Endpoint: /mcp/<clave>", { status: 200 });
    if (!env.ACCESO || url.pathname !== `/mcp/${env.ACCESO}`) return new Response("No autorizado", { status: 404 });
    const handler = createMcpHandler(() => crearServidor(env));
    return handler.fetch(request);
  },
};
