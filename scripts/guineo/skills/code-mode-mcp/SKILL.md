---
name: "code-mode-mcp"
description: "Úsala cuando una tarea use muchas herramientas MCP o datos grandes: trata las herramientas como archivos de código, cárgalas a demanda y filtra en el sandbox para ahorrar tokens."
---

# Modo código para MCP

Objetivo: no cargar todas las definiciones de herramientas ni pasar resultados intermedios por el modelo. Las herramientas se vuelven archivos de código y los datos se procesan en el sandbox (ej. de Anthropic: contexto de 150.000 a 2.000 tokens, ~98,7 % menos).

Antes de empezar, identifica: {SERVIDORES MCP} · {TAREA} · {CAMPOS PRIVADOS}.

## 01 Herramientas como archivos
- Genera `./servers/<servidor>/<herramienta>.ts` por cada herramienta de los servidores MCP.
- Cada archivo: entrada tipada, salida tipada y una sola llamada `callMCPTool()`.

## 02 Carga a demanda
- Nunca cargues todas las definiciones. Lista `./servers` y abre solo lo que la tarea necesita.
- Añade `search_tools(query, detail)` con niveles: nombre | descripción | esquema completo.

## 03 Filtrar en código
- Filtra, une y cuenta resultados dentro del sandbox.
- Al modelo devuelve solo un conteo y como máximo 5 filas, nunca el volcado completo.

## 04 Bucles en código
- Polling, reintentos y ramas se escriben como código que corre solo.
- Nada de ciclos "llamar herramienta + esperar" pasando por el modelo.

## 05 Privado por defecto
- El cliente reemplaza los campos privados por tokens ([EMAIL_1], [PHONE_1]).
- Los valores reales van de herramienta a herramienta; el modelo solo ve los tokens.

## 06 Skills reutilizables
- Guarda el código que funcione en `./skills/<nombre>.ts` con un `SKILL.md` al lado.
- Ejecuta todo el código generado en un sandbox con límites de tiempo y memoria.

## 07 Ideas de context-mode (18/12)
- Salidas grandes (logs, HTML, JSON, resultados de pruebas) se procesan en el sandbox y al modelo solo llega el resumen: errores, conteos y lo que cambió.
- Indexa lo que se lee seguido (RECURSOS.md, documentación de una API) y busca por palabra en vez de abrirlo entero cada vez.
- Continuidad: al terminar, guarda un resumen de la sesión (decisiones, pendientes, rutas) en un archivo de notas; la sesión siguiente empieza leyendo eso.
- Si Mui usa Claude Code en su laptop, el plugin context-mode (licencia Elastic 2.0) se puede instalar ahí; en la app de Claude no funciona.

## Cuándo NO usarla
- Tareas con 1–3 herramientas y resultados pequeños: el andamiaje cuesta más de lo que ahorra.