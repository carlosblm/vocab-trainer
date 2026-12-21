# Plan de desarrollo con agentes

**Versión 0.2 · 21 de diciembre de 2026 · Enfoque aprobado por Carlos; añade la auditoría del repositorio (§6.0)**

Define cómo se termina la aplicación desde el estado actual (F1 cerrada) con agentes orquestados en T3 Code. Si se aprueba, sustituye a §9 de la propuesta y al «Modo de aprendizaje» de `CLAUDE.md`. El resto de la propuesta sigue vigente, salvo lo que se indica en §8.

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

**Quitar la revisión de Carlos obliga a poner otra en su lugar.** Hoy no hay CI: ruff, mypy, import-linter y pytest se lanzan a mano (D-011, D-017). Por eso la primera fase construye los controles, no funcionalidad.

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
| Orquestador y arquitecto | Claude Code | Divide la fase, escribe los encargos y decide. Gasta poco si no implementa |
| Implementador | Antigravity por defecto; Claude Code en lo difícil | El grueso de los tokens va a la otra suscripción |
| Revisor | Siempre un proveedor distinto del que implementó | Un modelo tiende a no ver sus propios errores |
| Integrador | CI y fusión automática | No depende de la opinión de nadie |

**Reglas:**

1. **El encargo es autosuficiente.** Una tarea delegada en T3 crea un hilo que recibe solo el texto del encargo, no la conversación. Lo que no esté en el encargo o en `AGENTS.md` no existe para ese agente.
2. **Un agente que escribe por worktree.** En paralelo, solo tareas que no tocan los mismos archivos. Los worktrees no aíslan puertos ni bases de datos: cada uno usa su propio puerto y su propia base de Postgres.
3. **Máximo dos vueltas de corrección.** A la tercera, la tarea se para y sube al orquestador: casi siempre falla el encargo, no el código.
4. **Quien implementa no cambia los controles** (§4).

---

## 4. Controles que sustituyen a la revisión manual

| Control | Qué detecta | Bloquea |
|---|---|---|
| `scripts/verify.sh`: ruff, mypy, import-linter, pytest | Errores, tipos, arquitectura y regresiones | Sí |
| CI en cada PR: lo mismo dentro de la imagen, más las migraciones | Diferencias entre `.venv` e imagen (ya ocurrió: D-011, D-021) | Sí |
| Tests de aceptación escritos **antes** y por otro agente | Que el código haga lo pedido, no solo lo que el implementador entendió | Sí |
| Revisión cruzada contra el encargo | Lo que falta, lo que sobra y los atajos | Sí, si es grave |
| Arnés de evaluación (desde P2) | Calidad de lo que genera el modelo, invisible para los tests: `chore`, `forfeit`, `towner` | Al cambiar prompt, modelo o grafo |

El arnés se ejecuta en local y sube su informe con la PR, porque la CI no tiene GPU (D-024).

**Rutas protegidas.** Un agente atascado puede «arreglar» el test en vez del código. Cambiar esto exige la aprobación de Carlos:

- `tests/acceptance/`, `.github/` y `scripts/verify.sh`
- la configuración de ruff, mypy e import-linter
- `AGENTS.md`, el conjunto de evaluación y sus umbrales

**Solo Carlos**: gastar dinero, desplegar, credenciales, borrar datos reales y ampliar el alcance.

### Aislamiento

Trabajar sin pedir permisos exige acceso completo, y un worktree no limita lo que un agente puede leer o borrar en el resto del sistema.

- Una distribución de WSL dedicada, sin claves SSH ni credenciales personales y sin montar los discos de Windows (`[automount] enabled=false` en `/etc/wsl.conf`). *Por comprobar: que T3 y Ollama funcionen así.*
- Un token de GitHub limitado a este repositorio, y `main` protegida. El repositorio es público, así que la protección de ramas es gratuita. Ser público también significa que nada de `vocab.db`, del conjunto de evaluación con frases de libros ni de `.env` puede llegar a un commit (§10.1 de la propuesta).
- Una copia del `vocab.db`, nunca el original. La base que usa Carlos para estudiar queda fuera del alcance de los agentes.

---

## 5. Optimizar la autonomía

La autonomía se sube por niveles y con datos.

| Nivel | Cómo se trabaja | Se sube cuando |
|---|---|---|
| 1 | Un implementador, controles y Carlos aprueba cada PR | 3 tareas seguidas sin que Carlos corrija nada |
| 2 | Se añaden la revisión cruzada y la fusión automática | 5 tareas seguidas sin intervención |
| 3 | Varias tareas en paralelo, en worktrees | Una fase con como mucho 1 intervención por cada 5 tareas |
| 4 | Una fase entera a partir de su especificación | — |

Los umbrales son un punto de partida elegido a ojo, no una medición. Un error que llega a `main` baja un nivel.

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
5. **Tarea piloto**: la imagen no incluye `alembic.ini` ni `migrations/`, y lleva 406 MB de caché de `uv` (D-011); se fija Python con `.python-version`, y se borran los `*:Zone.Identifier`. Es pequeña, real y se comprueba sola.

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

**Aplazado**: F2b, la comparación de métodos de desambiguación (D-034, D-039). Hasta entonces sigue la política conservadora: 270 de 999 contextos con opción múltiple. Es la primera candidata después de P3, si esa cobertura molesta en el uso diario. **Esto revoca una alternativa que D-039 descartó**, así que necesita entrada propia en DECISIONES con el motivo: F2b exige una referencia etiquetada a mano por dos personas, que es justo la verificación manual que este plan reduce, y no desbloquea nada de P1 a P5.

---

## 7. Material para los agentes

### 7.1 `AGENTS.md` (sustituye al contenido de `CLAUDE.md`)

Se conservan de `CLAUDE.md` las secciones «Estructura», «Arquitectura», «Reglas duras», «Números medidos» y «Gestión de dependencias». Se eliminan «Modo de aprendizaje» y «Cómo trabajar conmigo». «Alcance» se sustituye por la referencia a este plan. Se añade:

```markdown
## Cómo se trabaja

- Tu encargo define el alcance. Si algo necesario falta o se contradice con
  docs/, para y devuelve la pregunta. No la resuelvas inventando.
- No hagas nada que el encargo no pida. Lo que veas de paso, anótalo en el
  informe final.
- Una tarea está terminada cuando `scripts/verify.sh` pasa. Pega su salida.
- No edites las rutas protegidas: tests/acceptance/, .github/,
  scripts/verify.sh, AGENTS.md, la configuración de ruff, mypy e
  import-linter, ni el conjunto de evaluación. Si crees que un test está mal,
  dilo y para.
- No desactives, saltes ni debilites un test para que pase.
- Toda decisión no trivial lleva entrada en docs/DECISIONES.md con lo
  descartado y el porqué, y firmada con «Decidida por: <agente>».
- Nunca: gastar dinero, desplegar, leer o escribir credenciales, tocar datos
  reales ni hacer push a main.

## Informe final

1. Qué se ha hecho, en tres líneas.
2. Salida de verify.sh.
3. Qué no se ha hecho o no se ha podido comprobar.
4. Qué documentos quedan desactualizados.
```

### 7.2 Plantilla de encargo

```markdown
# Encargo: <título>

**Objetivo**: qué tiene que ser cierto al terminar, en una frase.
**Contexto**: archivos que leer y decisiones que aplican (D-0XX).
**Dentro**: qué se cambia.
**Fuera**: qué no se toca.
**Criterios de aceptación**: comprobables con un comando.
**Tests de aceptación**: ruta, ya escritos.
**Aislamiento**: rama, puerto y base de datos de este worktree.
**Para y pregunta si**: condiciones concretas.
```

### 7.3 Instrucción para el revisor

```markdown
Revisa este diff contra su encargo. No lo corrijas.

Busca, en este orden:
1. Criterios de aceptación que no se cumplen aunque los tests pasen.
2. Tests debilitados, saltados o que no comprueban nada.
3. Cambios que el encargo no pedía.
4. Incumplimientos de AGENTS.md o de docs/DECISIONES.md.

Por cada hallazgo: archivo y línea, qué entrada produce qué resultado
incorrecto, y si es grave o menor. Si no encuentras nada grave, dilo; no
rellenes.
```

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

Se corrige en P0, **en el repositorio**, porque la copia del proyecto de Claude puede estar atrasada.

| Documento | Apartado | Cambio |
|---|---|---|
| Propuesta | §0 | El objetivo profesional pasa a ser el de §1 de este plan |
| Propuesta | §7.1, §7.2 | Entra LangChain; LangGraph se adelanta. CrewAI y AutoGen siguen descartados |
| Propuesta | §9 | Sustituido por §6 de este plan |
| Propuesta | §5.3 | Sin cambios |
| DECISIONES | D-026, D-028, D-030 | El cliente y el bucle pasan a LangChain y LangGraph. La política de reintentos y degradación se mantiene |
| DECISIONES | D-034, D-039 | F2b aplazada hasta después de P3, con entrada nueva que explique por qué se revoca lo que D-039 descartó. F2a pasa a ser P1 + P2 |
| DECISIONES | Entrada nueva, con el siguiente número libre | El cambio de forma de trabajar, decidido por Carlos |
| `CLAUDE.md` | Entero | `@AGENTS.md` |

---

## 9. Riesgos

| Riesgo | Mitigación |
|---|---|
| Google suspende el acceso a Antigravity. Sus condiciones permiten desde el 1 de diciembre llamarlo desde otra herramienta, pero en noviembre hubo suspensiones usando T3, sin causa aclarada | Una sola cuenta, el binario oficial y sin proxies. Según Google, afecta solo a Antigravity y no al resto de la cuenta. Si ocurre, el plan sigue solo con Claude, más despacio y sin revisión cruzada entre proveedores |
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
