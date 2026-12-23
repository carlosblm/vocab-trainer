# Contexto del proyecto

Aplicación de estudio de vocabulario a partir del `vocab.db` de Kindle.

**Antes de proponer o escribir nada, lee** lo que cite tu encargo y:
- `docs/plan_desarrollo_agentes.md` — cómo se trabaja y en qué fase está el
  proyecto. Donde contradiga a los demás documentos, manda el plan
- El índice de `docs/DECISIONES.md` — decisiones ya tomadas y por qué. Abre
  las entradas que afecten a lo que vas a cambiar

**Consulta cuando la tarea lo toque:**
- `docs/propuesta_vocabulario.md` — fuente de verdad del diseño. Lee los
  apartados de la parte que cambias
- `docs/esquema_vocab.md` — formato del archivo de entrada y cifras del corpus

**Si escribes un encargo**, lee antes la propuesta y las decisiones que
afecten a la tarea, y cítalas en él.

## Estructura

Monorepo. El backend vive en `backend/`, con `src-layout`: el paquete es
`vocab` y su raíz es `backend/src/vocab/`. Todas las rutas de este archivo se
cuentan desde la raíz del repositorio. `frontend/` se crea en P3.

## Arquitectura

Hexagonal. Las dependencias apuntan siempre hacia el dominio. Cada capa es
una carpeta dentro de `backend/src/vocab/`.

| Capa | Qué contiene | Puede importar de |
|---|---|---|
| `domain/` | Entidades y reglas de negocio | Solo biblioteca estándar |
| `ports/` | Contratos (`Protocol`) y objetos de transferencia | `domain/` |
| `application/` | Casos de uso: orquestan dominio y puertos | `domain/`, `ports/` |
| `adapters/` | Implementaciones de los puertos (Kindle, Postgres, spaCy) | `domain/`, `ports/` |
| `cli/` | Adaptador de entrada y raíz de composición | Todas |

`cli/` es el único sitio donde se instancian los adaptadores concretos y se
inyectan en los casos de uso. Si un cambio obliga a romper una de estas
reglas, para y devuélvelo en el informe.

## Alcance

El proyecto avanza por las fases P0–P6 de §6 de
`docs/plan_desarrollo_agentes.md`, que sustituye a §9 de la propuesta. Tu
encargo dice en qué fase estás y qué entra en él.

## Reglas duras

- `backend/src/vocab/domain/` no importa nada de terceros. Ni SQLAlchemy, ni
  spaCy, ni Pydantic. Solo biblioteca estándar.
- Entidad de dominio y tabla de SQLAlchemy son clases distintas, con una
  función de traducción entre ellas. Nunca una sola clase con anotaciones.
- Las dependencias entran por parámetro, no se instancian dentro de quien las
  usa. Es lo que permite probar el caso de uso sin base de datos ni spaCy.
- Ningún nombre de modelo LLM escrito en Python (D-007).
- **Todo identificador en inglés**: variables, constantes, funciones, clases,
  argumentos, nombres de test, tablas y columnas.
  Documentación, docstrings, comentarios y mensajes de commit en **español**.
- Toda configuración por variables de entorno. Cero rutas absolutas.
- Decisión por defecto: **no usar un LLM**. Cada uso debe justificarse.
- El `vocab.db` real no se commitea nunca. Los tests que lo necesitan leen la
  ruta de `VOCAB_TEST_DATA` y se saltan si no existe.
- Nada de `# type: ignore` ni `# noqa` sin un comentario que justifique por qué
  no se puede arreglar la causa.

## Números medidos

No los inventes ni los deduzcas. Las cifras del corpus están en
`docs/esquema_vocab.md`.

Un valor esperado solo se actualiza si describe el corpus y lo has vuelto a
medir; di en el informe el valor anterior, el nuevo y el comando. Si comprueba
comportamiento, no lo cambies: para y devuélvelo en el informe.

## Gestión de dependencias

`uv` con `pyproject.toml` (PEP 621) y `uv.lock`. No generes `requirements.txt`
ni uses `pip install` directamente.

## Cómo se trabaja

- Tu encargo define el alcance. Si algo necesario falta o se contradice con
  docs/, para y devuelve la pregunta. No la resuelvas inventando.
- No hagas nada que el encargo no pida. Lo que veas de paso, anótalo en el
  informe final.
- Una tarea está terminada cuando `scripts/verify.sh` pasa. Pega su salida.
- No edites las rutas protegidas. Si crees que un test está mal, dilo y para.
  Son estas:
  - `backend/tests/acceptance/`, `.github/` y `scripts/verify.sh`
  - en cualquier carpeta: `AGENTS.md`, `CLAUDE.md`, `conftest.py`,
    `ruff.toml`, `.ruff.toml`, `mypy.ini`, `.mypy.ini`, `.importlinter`,
    `setup.cfg`, `pytest.toml`, `.pytest.toml`, `pytest.ini` y `.pytest.ini`
  - en cualquier `pyproject.toml`: `[tool.ruff]`, `[tool.mypy]`,
    `[tool.importlinter]` y `[tool.pytest]`, con sus subsecciones
  - el conjunto de evaluación y sus umbrales, que se crean en P2
- No desactives, saltes ni debilites un test para que pase.
- Toda decisión no trivial lleva entrada en docs/DECISIONES.md con lo
  descartado y el porqué, y firmada con «Decidida por: <agente>».
- Nunca: gastar dinero, desplegar, tocar datos reales ni hacer push a main.
- Puedes leer `.env`, pero nunca escribas, muestres ni commitees credenciales.
- «Datos reales» son el `vocab.db` original del Kindle y la base de datos que
  usa Carlos para estudiar. `VOCAB_TEST_DATA` apunta a una copia del
  `vocab.db`, y leerla está permitido. La copia tampoco se commitea.

## Informe final

1. Qué se ha hecho, en tres líneas.
2. Salida de verify.sh.
3. Qué no se ha hecho o no se ha podido comprobar.
4. Qué documentos quedan desactualizados.
