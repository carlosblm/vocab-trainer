#!/usr/bin/env bash
# Controles que sustituyen a la revisión manual (§4 del plan): los mismos en
# local y en la CI. Ejecuta todos aunque falle uno, para que el informe los
# muestre juntos, y termina con error si falla cualquiera.
#
# Necesita Docker (los tests de integración levantan su propio PostgreSQL) y
# el léxico oewn:2025 en WN_DATA_DIR: sin él, sus tests fallan en vez de
# saltarse. Solo se saltan, por diseño, los que necesitan el vocab.db real
# (VOCAB_TEST_DATA) u Ollama (OLLAMA_BASE_URL).

set -uo pipefail

cd "$(dirname "$0")/../backend"
export VOCAB_REQUIRE_LEXICON=1

failed=()

step() {
    local name=$1
    shift
    echo
    echo "==> $name"
    if ! "$@"; then
        failed+=("$name")
    fi
}

step "uv lock --check" uv lock --check
uv run --frozen python --version
step "ruff" uv run --frozen ruff check .
step "mypy" uv run --frozen mypy
step "import-linter" uv run --frozen lint-imports
step "pytest" uv run --frozen pytest -rs

echo
if ((${#failed[@]})); then
    echo "verify.sh: FALLA (${failed[*]})"
    exit 1
fi
echo "verify.sh: OK"
