# Conector MCP de API-Football (Guineo Comunicaciones)

Servidor MCP en Cloudflare Workers para que Claude y los agentes de Guineo consulten API-Football sin buscar en la web.

**Herramientas** (todas de solo lectura): `futbol_buscar_liga`, `futbol_buscar_equipo` (con URL del escudo), `futbol_tabla`, `futbol_partidos`, `futbol_partido_detalle` (goles, tarjetas, estadísticas y alineaciones en 1 consulta), `futbol_plantel`, `futbol_jugador`, `futbol_goleadores`, `futbol_cuota`.

**Caché en Workers KV** (plan gratis: 100 consultas al día, se reinicia a las 19:00 de Ecuador): ligas, equipos y partidos terminados 30 días; planteles y jugadores 7 días; tabla y goleadores 6 h; próximos partidos 1 h; en vivo 60 s. Con menos de 15 consultas responde desde el caché y avisa.

## Desplegar (una sola vez)
1. En GitHub → Settings → Secrets and variables → Actions, crear:
   - `API_FOOTBALL_KEY`: la clave de dashboard.api-football.com
   - `MCP_ACCESO`: una palabra secreta inventada (va en la URL del conector)
   - `CF_API_TOKEN` con permisos **Workers Scripts: Edit** y **Workers KV Storage: Edit** (y `CF_ACCOUNT_ID`, que ya existe)
2. Actions → **Desplegar conector API-Football** → Run workflow.
3. En claude.ai → Configuración → Conectores → Agregar conector personalizado → URL: `https://api-football-mcp.<tu-subdominio>.workers.dev/mcp/<MCP_ACCESO>`

## Probar sin gastar consultas
`npm install && npm run build && node test/prueba.mjs`
