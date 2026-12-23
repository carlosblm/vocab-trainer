# Plan de desarrollo con agentes

**Versión 0.3 · 23 de diciembre de 2026 · Aprobado por Carlos; añade el reparto, los modelos y el aislamiento que ha fijado hasta cerrar P1 (§3, §4)**

Define cómo se termina la aplicación desde el estado actual (F1 cerrada) con agentes orquestados en T3 Code. Sustituye a §9 de la propuesta y al «Modo de aprendizaje» de `CLAUDE.md`. El resto de la propuesta sigue vigente, salvo lo que se indica en §8.

---

## 1. Qué cambia

| | Antes | Ahora |
|---|---|---|
| Objetivo profesional | Entender y defender cada línea | Demostrar que sé dirigir y optimizar agentes que construyen software, con datos |
| Quién implementa | Un agente, pieza a pieza | Varios agentes, coordinados desde T3 |
| Quién verifica | Carlos revisa cada salida | Controles automáticos y un revisor de otro proveedor |
| Qué decide Carlos | Todo | La especificación de cada fase, lo irreversible y la demo final de cada fase |
| LangChain | Descartado; LangGraph solo en F5 | LangChain, LangGraph y Langfuse en la aplicación desde la fase P1 |

**Lo que no cambia: la aplicación no es multiagente (§5.3).** Muchos agentes la construyen, pero ella sigue siendo mayoritariamente determinista, con tres usos de IA. Son dos cosas distintas y conviene no mezclarlas en una entrevista.

**Quitar la revisión de Carlos obliga a poner otra en su lugar.** Antes de P0 no había CI: ruff, mypy, import-linter y pytest se lanzaban a mano (D-011, D-017). Por eso la primera fase construye los controles, no funcionalidad.

---

## 2. Dos capas que no se mezclan

| Capa | Herramientas | Cómo se paga |
|---|---|---|
| **Desarrollo**: quién escribe el código | T3 Code, con Claude Code y Antigravity | Suscripciones Claude Pro y Google AI Pro |
| **Aplicación**: qué se ejecuta | LangChain, LangGraph, Langfuse y Ollama | Local, sin coste; en producción, una API de pago |

LangChain no puede usar las suscripciones: sus modelos comerciales piden clave de API. Por eso LangChain va en la aplicación, contra Ollama, y T3 dirige el desarrollo.

**Descartado**: construir con LangGraph un orquestador de desarrollo propio. Duplica lo que hace T3 y añade un gasto de API. Puede ser un segundo proyecto, cuando haya datos de este.

---

## 3. Reparto de papeles

| Papel | Quién | Por qué |
|---|---|---|
| Orquestador y arquitecto | Claude Opus 5.6, en Claude Code | Divide la fase, escribe los encargos y los tests de aceptación, y decide. Gasta poco si no implementa |
| Implementador | Gemini 4 Neon con razonamiento High, en Antigravity, por defecto; Claude Opus 5.6, los controles y lo difícil | El grueso de los tokens va a la otra suscripción |
| Revisor | El que no ha implementado: Claude revisa a Gemini, y Gemini a Claude | Un modelo tiende a no ver sus propios errores |
| Integrador | CI, y Carlos, que fusiona todas las PR | La fusión automática llega en el nivel 2, con sus requisitos (§5) |

**Los papeles y los modelos son fijos hasta cerrar P1 (D-043).** Gemini 4 Neon es la gama media de Gemini 4 y va incluido en la suscripción; la CI y la revisión de Claude cubren sus errores.

**Reglas:**

1. **El encargo es autosuficiente.** Una tarea delegada en T3 crea un hilo que recibe solo el texto del encargo, no la conversación. Lo que no esté en el encargo o en `AGENTS.md` no existe para ese agente. Quien lo escribe lee antes la propuesta y las decisiones que afecten a la tarea, y las cita en él. También incluye el valor de las variables que necesita `scripts/verify.sh`: `WN_DATA_DIR` y `DATABASE_URL`.
2. **Un agente que escribe por worktree.** En paralelo, solo tareas que no tocan los mismos archivos. Los worktrees no aíslan puertos ni bases de datos: cada uno usa su propio puerto y su propia base de Postgres.
3. **Máximo dos vueltas de corrección.** A la tercera, la tarea se para y el orquestador avisa a Carlos: casi siempre falla el encargo, no el código.
4. **Quien implementa no cambia los controles** (§4).
5. **Cada revisión va en un hilo nuevo**, que recibe solo el encargo, el diff y la instrucción de §7.3. El revisor señala fallos; no corrige código. Su informe se pega en la PR antes de pedir a Carlos que la fusione.
6. **Ningún agente fusiona una PR ni activa la fusión automática, y nadie hace push a `main`.** Tampoco se prueba si el token puede fusionar. En el nivel 1, cada PR parte de `main` actualizada, y la siguiente no empieza hasta que Carlos fusiona la anterior.
7. **Los modelos no se cambian sin la aprobación de Carlos.** El orquestador puede proponérselo si una tarea agota las dos vueltas y el fallo no es del encargo, o si se acaba la cuota.

---

## 4. Controles que sustituyen a la revisión manual

| Control | Qué detecta | Bloquea |
|---|---|---|
| `scripts/verify.sh`: ruff, mypy, import-linter, pytest | Errores, tipos, arquitectura y regresiones | Sí |
| CI en cada PR: lo mismo en el job `verify`; el job `image` construye la imagen y comprueba que carga spaCy y el léxico y que migra una base vacía, sin ejecutar los tests dentro (D-011) | Diferencias entre `.venv` e imagen (ya ocurrió: D-011, D-021) | Sí; `image`, desde que se cierre la tarea piloto |
| Tests de aceptación escritos **antes** y por otro agente | Que el código haga lo pedido, no solo lo que el implementador entendió | Sí |
| Revisión cruzada contra el encargo | Lo que falta, lo que sobra y los atajos | Sí, si es grave |
| Arnés de evaluación (desde P2) | Calidad de lo que genera el modelo, invisible para los tests: `chore`, `forfeit`, `towner` | Al cambiar prompt, modelo o grafo |

El arnés se ejecuta en local y sube su informe con la PR, porque la CI no tiene GPU (D-024).

**Rutas protegidas.** Un agente atascado puede «arreglar» el test en vez del código. Cambiar esto exige la aprobación de Carlos:

- los tests de aceptación, `.github/` y `scripts/verify.sh`
- la configuración de ruff, mypy, import-linter y pytest, y los archivos que pueden anularla
- `AGENTS.md`, `CLAUDE.md`, el conjunto de evaluación y sus umbrales

La lista completa está en `AGENTS.md`, y la comprueba el check `protected-paths`. En el nivel 1, su rojo avisa pero no bloquea: Carlos aprueba el cambio fusionando la PR (D-041).

**Solo Carlos**: fusionar, gastar dinero, desplegar, crear o cambiar credenciales, borrar datos reales y ampliar el alcance. Los agentes pueden leer `.env`, pero nunca escriben, muestran ni commitean credenciales.

### Aislamiento

Trabajar sin pedir permisos exige acceso completo, y un worktree no limita lo que un agente puede leer o borrar en el resto del sistema.

**Riesgo aceptado por Carlos el 23 de diciembre de 2026 (D-044)**: no hay distribución de WSL dedicada ni sandbox, y los agentes pueden leer `.env` y sus `vocab.db`. Lo que impide escribir o borrar fuera del repositorio es una regla, no el entorno.

Siguen en pie:

- Nadie escribe ni borra fuera del repositorio y sus worktrees, salvo cachés y archivos temporales de las herramientas.
- El `vocab.db` se lee desde `VOCAB_TEST_DATA`, que apunta a una copia, y no se commitea. La base que usa Carlos para estudiar no se toca.
- Un token de GitHub limitado a este repositorio, y `main` protegida. El repositorio es público, así que la protección de ramas es gratuita. Ser público también significa que nada de `vocab.db`, del conjunto de evaluación con frases de libros ni de `.env` puede llegar a un commit (§10.1 de la propuesta).

---

## 5. Optimizar la autonomía

La autonomía se sube por niveles y con datos.

| Nivel | Cómo se trabaja | Se sube cuando |
|---|---|---|
| 1 | Un implementador, controles, revisión cruzada, y Carlos fusiona cada PR | 3 tareas seguidas sin que Carlos corrija nada, y los requisitos de abajo |
| 2 | Se añade la fusión automática | 5 tareas seguidas sin intervención |
| 3 | Varias tareas en paralelo, en worktrees | Una fase con como mucho 1 intervención por cada 5 tareas |
| 4 | Una fase entera a partir de su especificación | — |

Los umbrales son un punto de partida elegido a ojo, no una medición. Un error que llega a `main` baja un nivel.

**Requisitos para subir al nivel 2**, además del umbral:

- Una puerta de aprobación para las rutas protegidas, con un *environment* de GitHub que tenga a Carlos como revisor obligatorio (D-041).
- Que el token de los agentes no pueda fusionar por su cuenta. Recortar sus permisos no basta: GitHub pide el mismo, `Contents: write`, para subir una rama y para fusionar una PR. En el nivel 1, Carlos acepta ese riesgo (D-044).
- Que Carlos decida quién activa la fusión automática, porque la regla 6 de §3 se lo prohíbe a los agentes.

**Registro por tarea** (`docs/agentes/registro.csv`): tarea, nivel, implementador, revisor, si pasó los controles a la primera, vueltas de corrección, intervenciones de Carlos, duración, y errores descubiertos después de fusionar. Lo que se pueda sacar de git y de la CI se saca de ahí, porque un agente que informa sobre sí mismo no es una fuente fiable.

**Retrospectiva al cerrar cada fase**: cada intervención se convierte en una regla de `AGENTS.md`, un control o un cambio en la plantilla del encargo. Es donde se aprende a optimizar.

**Este registro es la evidencia profesional.** «Uso agentes» lo dice cualquiera. «Pasé de X a Y intervenciones por tarea, y estos tres cambios lo consiguieron» no.

---

## 6. Fases

### 6.0 Estado del repositorio el 21 de diciembre de 2026

Auditoría hecha por Claude sobre `main` (`adf0d16`, último commit del 18 de noviembre), en un clon limpio:

| Comprobación | Resultado |
|---|---|
| ruff | Sin errores |
| mypy estricto | Sin errores en 82 archivos |
| import-linter | 2 contratos cumplidos, 0 rotos |
| pytest unitarios | 221 pasan |
| pytest de integración | No ejecutados: el entorno de la auditoría no tiene Docker. 7 se saltan por diseño (`vocab.db` real, exportación de septiembre, Ollama) |
| Código de F2 | Ninguno. Ni LangChain, ni LangGraph, ni Langfuse en `pyproject.toml` ni en `src/` |
| D-039 y D-040 | Registradas en el repositorio. La copia de `knowledge/` del proyecto está atrasada: llega a D-038 y a la propuesta 1.12; el repositorio tiene la 1.13 |
| CI | No existe `.github/` |
| Visibilidad | Público |

Hallazgos que cambian el plan:

1. **El problema de la imagen sigue ahí.** El `Dockerfile` no copia `alembic.ini` ni `migrations/`, y `uv sync` deja su caché dentro de la imagen. La tarea piloto es válida.
2. **Python distinto en local y en la imagen.** `requires-python = ">=3.12"` sin `.python-version`: `uv` eligió 3.13 en la auditoría, y la imagen usa 3.12. Es la misma clase de diferencia que D-011. Entra en la tarea piloto: fijar la versión con `.python-version`.
3. **Basura de Windows commiteada.** Cuatro archivos `*:Zone.Identifier` en `docs/` y `notebooks/`. Entran en la tarea piloto, más la regla en `.gitignore`.
4. **D-039 ya divide F2 en F2a (arnés, juez, Langfuse) y F2b (sentidos).** P2 de este plan equivale a F2a. Aplazar F2b contradice D-039, que descartó expresamente aplazar la desambiguación hasta después de F3. Ver P6 y §8.

### P0 · Controles (nivel 1)

1. Auditoría: hecha (§6.0). El orquestador solo confirma que `main` no ha cambiado y que los tests de integración pasan con Docker.
2. `AGENTS.md` como fuente única, y `CLAUDE.md` con una sola línea: `@AGENTS.md`.
3. `scripts/verify.sh`, CI y rutas protegidas.
4. Plantilla de encargo y registro.
5. **Tarea piloto**: la imagen no incluye `alembic.ini` ni `migrations/`, y lleva 406 MB de caché de `uv` (D-011); se fija Python con `.python-version`, y se borran los `*:Zone.Identifier`. Es pequeña, real y se comprueba sola. La implementa Gemini y la revisa Claude. No se lanza hasta que Carlos confirme que `main` está protegida y el token limitado, y Gemini pasa `scripts/verify.sh` completo en su entorno antes de tocar nada.
6. `--no-dev` en la imagen, después de la piloto. Lo añadió Carlos el 21 de diciembre, al aprobar los encargos de P0.

**Termina cuando** la tarea piloto va del encargo a `main` y Carlos solo aprueba, y un test roto a propósito bloquea la fusión.

### P1 · LangChain y LangGraph (nivel 1 → 2)

1. `ChatOllama` sustituye al cliente `httpx`, dentro del adaptador.
2. LangGraph sustituye al bucle escrito a mano (§7.3): generar → validar → reintentar con el motivo o degradar.
3. Langfuse registra cada ejecución.

**Qué aporta**: trazas por nodo, cambio de proveedor en P5 sin otro cliente propio, y un sitio donde añadir el juez en P4.

**Riesgo conocido**: D-004 encontró una capa intermedia que perdía `think` sin avisar. La documentación de `ChatOllama` dice que `reasoning=False` lo desactiva, pero hay un informe de fallo con `qwen3:4b`. Por eso, lo primero es un test contra el Ollama real que compruebe que `content` llega limpio.

**Arquitectura**: `domain/` sigue sin importar nada de terceros. El grafo es un adaptador detrás de un puerto, y los validadores siguen siendo funciones del dominio.

**Termina cuando** los tests de comportamiento de F1 pasan con el grafo, incluidas todas las degradaciones, y el bucle antiguo está borrado.

### P2 · Evaluación (nivel 2)

1. Conjunto de 100 casos con semilla, más los casos conocidos (`chore`, `forfeit`, `hotly`, `barge`).
2. Métricas deterministas, latencia y degradación.
3. Juez J1–J2.
4. Primera optimización: prompt `v1` frente a `v2`.

**Etiquetado**: Claude y Gemini etiquetan por separado. Carlos resuelve solo los desacuerdos y revisa unas 20 coincidencias. Es la única verificación manual del plan. Se puede quitar, pero entonces no se puede afirmar cuánto acierta el juez.

**Termina cuando** un comando compara dos configuraciones y dice cuál se queda, con una regla escrita antes.

### P3 · Producto (nivel 3)

Primero se fija el contrato OpenAPI. Después, en paralelo:

- API FastAPI
- interfaz Angular
- FSRS
- `preposition_cloze` (determinista y ya especificado en D-009)

**Termina cuando** Carlos estudia una semana con la aplicación sin tocar la terminal.

### P4 · Frases nuevas (nivel 3 → 4)

`cloze_generated`, la métrica J3 y el juez como nodo del grafo.

**Termina cuando** ninguna frase llega al usuario sin pasar por el juez, y el arnés mide cuántas malas deja pasar.

### P5 · Producción (nivel 4, con dos paradas)

Azure Container Apps, proveedor de API y comparación entre local y API.

Carlos decide antes: la cuenta de Azure y el gasto máximo. Las suscripciones no sirven para la aplicación desplegada.

### P6 · Cierre

README, demo y un informe con los datos del registro: qué funcionó, qué no y cuánto costó.

**Aplazado**: F2b, la comparación de métodos de desambiguación (D-034, D-039). Hasta entonces sigue la política conservadora: 270 de 999 contextos con opción múltiple. Es la primera candidata después de P3, si esa cobertura molesta en el uso diario. **Esto revoca una alternativa que D-039 descartó**, y el motivo está en D-045: F2b exige otra referencia etiquetada, con Carlos resolviendo los desacuerdos (D-034), que es justo la verificación manual que este plan reduce, y no desbloquea nada de P1 a P5.

---

## 7. Material para los agentes

Los textos de §7.1 a §7.3 se escribieron en P0 y viven en su archivo. No se copian aquí, para que no haya dos versiones.

### 7.1 Reglas para los agentes

[`AGENTS.md`](../AGENTS.md). `CLAUDE.md` solo lo importa.

### 7.2 Plantilla de encargo

[`docs/agentes/plantilla_encargo.md`](agentes/plantilla_encargo.md).

### 7.3 Instrucción para el revisor

[`docs/agentes/instruccion_revisor.md`](agentes/instruccion_revisor.md).

### 7.4 Primer prompt: P0

Para un hilo nuevo de T3 con Claude Code, en modo supervisado. Antes, copia este plan a `docs/plan_desarrollo_agentes.md`.

```markdown
Eres el orquestador de este proyecto. Lee docs/plan_desarrollo_agentes.md
entero, docs/propuesta_vocabulario.md, docs/DECISIONES.md y CLAUDE.md. Donde
se contradigan, manda el plan.

Vamos a ejecutar la fase P0. La auditoría ya está hecha (§6.0 del plan).
Sin modificar nada:

1. Comprueba que main sigue en adf0d16 o dime qué ha cambiado desde entonces.
2. Ejecuta `uv run pytest tests/integration` desde backend/, con Docker
   arrancado. Pega el resultado real, incluidos los saltados y por qué.
3. Dime qué de §6.0 no coincide con lo que ves.

Después propón los encargos de los pasos 2 a 5 de P0 con la plantilla de
§7.2, diciendo cuáles delegarías en Antigravity y cuáles harías tú, y en qué
orden. El paso 3 (verify.sh, CI, rutas protegidas) va antes que la tarea
piloto, porque la piloto tiene que pasar por la CI. Para ahí: los apruebo yo
antes de que se ejecute ninguno.
```

---

## 8. Qué contradice de los documentos actuales

Corregido en P0, **en el repositorio**: la copia del proyecto de Claude puede estar atrasada.

| Documento | Apartado | Cambio |
|---|---|---|
| Propuesta | §0 | El objetivo profesional pasa a ser el de §1 de este plan |
| Propuesta | §7.1, §7.2 | Entra LangChain; LangGraph se adelanta. CrewAI y AutoGen siguen descartados |
| Propuesta | §9 | Sustituido por §6 de este plan |
| Propuesta | §5.3 | Sin cambios |
| DECISIONES | D-026, D-028, D-030 | El cliente y el bucle pasan a LangChain y LangGraph. La política de reintentos y degradación se mantiene |
| DECISIONES | D-034, D-039 | F2b aplazada hasta después de P3; D-045 explica por qué se revoca lo que D-039 descartó. F2a pasa a ser P1 + P2 |
| DECISIONES | D-043 y D-044, nuevas | El cambio de forma de trabajar y el riesgo de no aislar a los agentes, decididos por Carlos |
| `CLAUDE.md` | Entero | `@AGENTS.md` |

---

## 9. Riesgos

| Riesgo | Mitigación |
|---|---|
| Google suspende el acceso a Antigravity. Sus condiciones permiten desde el 1 de diciembre llamarlo desde otra herramienta, pero en noviembre hubo suspensiones usando T3, sin causa aclarada | Una sola cuenta, el binario oficial y sin proxies. Según Google, afecta solo a Antigravity y no al resto de la cuenta. Si ocurre, el orquestador propone a Carlos seguir solo con Claude, más despacio y sin revisión cruzada entre proveedores |
| Un agente sin aislar expone credenciales, o escribe o borra fuera del repositorio | Aceptado por Carlos (D-044). Quedan las reglas de §4, el token limitado a este repositorio y `main` protegida |
| Los límites de Claude Pro frenan el trabajo. Tiene ventana de cinco horas y límite semanal, y los comparte con el chat | Claude dirige y revisa; Antigravity implementa |
| Los agentes acumulan complejidad que nadie ha leído | import-linter, el revisor busca lo que sobra, y una tarea de simplificación al cerrar cada fase |
| Carlos no puede defender el proyecto en una entrevista | Cada fase termina con una página: decisiones, alternativas descartadas y números. Se lee, no se verifica |
| Optimizar el proceso sustituye a terminar la aplicación | Ninguna mejora del proceso fuera de P0 y de las retrospectivas |

---

## 10. Fuentes

Consultadas el 21 de diciembre de 2026.

- Antigravity, condiciones de uso con otras herramientas: https://antigravity.google/docs/faq
- Suspensión de una cuenta usando T3: https://github.com/pingdotgg/t3code/issues/41536
- T3 Code, delegación, worktrees y permisos: https://flaviocopes.com/t3-code/
- T3 Code, qué recibe una tarea delegada: https://openorchestrators.org/players/t3-code/
- Claude, uso del plan desde otras aplicaciones: https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- `AGENTS.md` en Claude Code: https://code.claude.com/docs/en/memory
- `ChatOllama`, parámetro `reasoning`: https://reference.langchain.com/python/langchain-ollama/chat_models/ChatOllama/reasoning
- Fallo de `reasoning=False` con `qwen3:4b`: https://github.com/langchain-ai/langchain/issues/33041
- Claves de API en Deep Agents: https://docs.langchain.com/oss/python/deepagents/quickstart
