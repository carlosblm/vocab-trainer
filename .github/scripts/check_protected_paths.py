"""Falla si una PR cambia una ruta protegida (§4 del plan, D-041).

Uso: check_protected_paths.py <base> <head>

Compara `head` con su ancestro común con `base`, así que solo cuenta lo que
aporta la PR. Lee los archivos como objetos de git: nunca los ejecuta ni los
saca al disco.
"""

import os
import subprocess
import sys
import tomllib
from pathlib import PurePosixPath

# La lista de §4 del plan, ampliada en D-041. Falta el conjunto de evaluación
# con sus umbrales: aún no existe (P2), y su ruta se añade aquí en la misma PR
# que lo cree.
PROTECTED_DIRECTORIES = ("backend/tests/acceptance", ".github")
PROTECTED_FILES = ("scripts/verify.sh",)

# Protegidos en cualquier carpeta: actúan sobre la suya, o anulan desde ella lo
# que dice la raíz.
PROTECTED_NAMES = (
    # Reglas para los agentes.
    "AGENTS.md",
    "CLAUDE.md",
    # Puede saltar, filtrar o modificar los tests de su carpeta.
    "conftest.py",
    # Anulan la configuración de pyproject.toml sin tocarla.
    "ruff.toml",
    ".ruff.toml",
    "mypy.ini",
    ".mypy.ini",
    ".importlinter",
    "setup.cfg",
    "pytest.toml",
    ".pytest.toml",
    "pytest.ini",
    ".pytest.ini",
)

PROTECTED_TOOLS = ("ruff", "mypy", "importlinter", "pytest")


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE).stdout


def changed_paths(base: str, head: str) -> list[str]:
    # Sin detección de renombrados: mover un archivo protegido tiene que verse
    # como un borrado de su ruta original.
    output = git("diff", "--no-renames", "--name-only", "-z", base, head)
    return [path for path in os.fsdecode(output).split("\0") if path]


def protected_sections(revision: str, path: str) -> dict[str, object]:
    if not git("ls-tree", revision, "--", path):
        return {}
    tools = tomllib.loads(git("show", f"{revision}:{path}").decode()).get("tool", {})
    return {name: tools[name] for name in PROTECTED_TOOLS if name in tools}


def is_protected(path: str) -> bool:
    return (
        path in PROTECTED_FILES
        or PurePosixPath(path).name in PROTECTED_NAMES
        or any(
            path == directory or path.startswith(f"{directory}/")
            for directory in PROTECTED_DIRECTORIES
        )
    )


def violations(base: str, head: str) -> list[str]:
    found = []
    for path in changed_paths(base, head):
        # El nombre lo elige la PR: repr() evita que un salto de línea cuele
        # órdenes de GitHub Actions en el registro.
        if is_protected(path):
            found.append(repr(path))
        elif PurePosixPath(path).name == "pyproject.toml":
            try:
                before = protected_sections(base, path)
                after = protected_sections(head, path)
            except (UnicodeDecodeError, tomllib.TOMLDecodeError):
                found.append(f"{path!r}: no se puede leer como TOML")
                continue
            found += [
                f"{path!r}: [tool.{name}]"
                for name in PROTECTED_TOOLS
                if before.get(name) != after.get(name)
            ]
    return found


def main() -> int:
    base, head = sys.argv[1:]
    merge_base = git("merge-base", base, head).decode().strip()
    found = violations(merge_base, head)
    if not found:
        print("protected-paths: OK")
        return 0
    print("protected-paths: FALLA. La PR cambia rutas protegidas:")
    for item in found:
        print(f"  - {item}")
    print("Solo Carlos puede aprobar estos cambios, fusionando la PR.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
