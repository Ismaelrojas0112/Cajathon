# Cajathon

Harness de agente para este proyecto: skills en `.claude/skills/`, hooks en `.claude/hooks/`, config en `.claude/settings.json`.

## Proyecto

**CicloPago** (desafío NEG-01 de Caja Trujillo): una herramienta web que estima el ciclo estacional de un negocio y genera un plan de pagos con cuotas de monto y periodo variables, sin superar el factor Cuota/Utilidad Neta del producto en ninguna etapa. El concepto completo está en `Concept Solution NEG-01 — commit&profit.md`. Léelo antes de planificar.

**Memoria del proyecto:** `docs/memoria.md` registra el contexto del reto, las decisiones tomadas, los hechos verificados y las preguntas abiertas. Léelo al empezar cada sesión y actualízalo al terminarla: cada decisión nueva lleva fecha y las reemplazadas se marcan, no se borran.

- Stack previsto: Python (pandas, statsmodels), FastAPI, OR-Tools o PuLP, PostgreSQL/Supabase, React con Recharts, y un agente LLM con tool calling.
- El motor financiero (TEA a TED base 360, seguros, orden de imputación, factor por etapa) es determinista y se valida con pruebas contra cálculos manuales. Es el sitio principal para usar `tdd`.
- El agente LLM solo explica resultados del motor y no inventa cifras. Para construirlo, usa la skill `claude-api`.
- Solo se usan datos sintéticos, nunca datos reales de clientes.

## Agent skills

### Issue tracker

Markdown local: los specs y tickets están en `.scratch/<feature>/`, y el estado va en una línea `Status:`. Ver `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: un `GLOSSARY.md` y `docs/adr/` en la raíz, que se crean cuando hacen falta. Ver `docs/agents/domain.md`.

Para cambiar de tracker (por ejemplo, a GitHub), edita `docs/agents/issue-tracker.md` o vuelve a ejecutar `/setup-matt-pocock-skills`.

## Flujo de trabajo

1. **Entender**: `/grilling` (entrevista para afinar una idea) o `/grill-with-docs` (lo mismo, y además escribe glosario y ADRs). `research` para leer documentación de fuentes primarias. `prototype` para responder una pregunta de diseño con código desechable.
2. **Planificar**: `/to-spec` convierte la conversación en un spec; `/to-tickets` lo parte en tickets con dependencias.
3. **Construir**: `/implement` para una pieza de trabajo; `/implement-spec` para un spec completo con subagentes en paralelo. Ambos usan `tdd`.
4. **Revisar**: `review-changes` revisa el diff en dos ejes, estándares y spec. Es distinta del `/code-review` integrado de Claude Code, que busca bugs; usa los dos.
5. **Entregar**: `pr` para redactar la descripción del PR. `/handoff` si la sesión se queda sin contexto.

Para frontend y UI, usa `/impeccable` (diseño, auditoría, pulido, animación, design system). Para bugs difíciles, `diagnosing-bugs`. Para arquitectura, `codebase-design` (vocabulario de módulos profundos) y `/improve-codebase-architecture`. Para editar skills o este archivo, `writing-for-agents`.

## Reglas

- Un hook bloquea los comandos de git destructivos: `push --force`, `reset --hard`, `clean -f`, `branch -D`, `checkout .`, `restore .`. Si hace falta uno, pídeselo al usuario. Las reglas están en `.claude/hooks/block-dangerous-git.py`.
- Si existen `GLOSSARY.md` y `docs/adr/`, usa su vocabulario y respeta las decisiones registradas.
- Las tareas grandes se trabajan como rebanadas verticales (una prueba, una implementación) y no por capas.
