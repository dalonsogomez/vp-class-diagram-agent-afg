#!/usr/bin/env bash
# ingest-wikiforge.sh
#
# Indexa el repo `vp codebase` en WikiForge (Fairlead + Cognee + Kuzu) como
# dataset `visual-paradigm-iweb-afg`. Idempotente: si ya hay un .kg/last_index.json
# previo, fairlead hace ingesta incremental por mtime.
#
# Prerrequisitos:
#   - Ollama corriendo en localhost:11434 (autenticado con `ollama login` para
#     modelos :cloud).
#   - bge-m3 descargado: `ollama pull bge-m3`.
#   - Fairlead/WikiForge instalado y disponible como `fairlead` o `wikiforge`
#     en el PATH (`uv pip install -e ~/Developer/claude/code-projects/WikiForge`).
#   - Variables del .env del cognee-mcp aplicadas (ver ADR 0006 de WikiForge).
#
# Uso:
#   cd /path/to/vp-class-diagram-agent-afg/courseware/iweb-afg-codebase
#   bash scripts/ingest-wikiforge.sh           # ingesta incremental
#   bash scripts/ingest-wikiforge.sh --rebuild # ingesta completa desde cero
#   bash scripts/ingest-wikiforge.sh --minimal # solo informe/guía/JSON canónicos

set -euo pipefail

# 0. Localizar binario
if command -v fairlead >/dev/null 2>&1; then
  BIN=fairlead
elif command -v wikiforge >/dev/null 2>&1; then
  BIN=wikiforge
else
  echo "ERROR: fairlead/wikiforge no está en el PATH." >&2
  echo "  Instala con: uv pip install -e ~/Developer/claude/code-projects/WikiForge" >&2
  exit 1
fi

if command -v ollama >/dev/null 2>&1; then
  OLLAMA_BIN=ollama
elif [ -x /usr/local/bin/ollama ]; then
  OLLAMA_BIN=/usr/local/bin/ollama
elif [ -x /opt/homebrew/bin/ollama ]; then
  OLLAMA_BIN=/opt/homebrew/bin/ollama
elif [ -x /Applications/Ollama.app/Contents/Resources/ollama ]; then
  OLLAMA_BIN=/Applications/Ollama.app/Contents/Resources/ollama
else
  echo "ERROR: Ollama responde por HTTP, pero no se encuentra el binario 'ollama'." >&2
  echo "  Revisa /usr/local/bin, /opt/homebrew/bin o /Applications/Ollama.app/Contents/Resources." >&2
  exit 3
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "==> Repo: $REPO_ROOT"
echo "==> Binario: $BIN"
echo "==> Ollama: $OLLAMA_BIN"

# 1. Verificar Ollama + bge-m3
if ! curl -sfo /dev/null http://localhost:11434/api/tags; then
  echo "ERROR: Ollama no responde en localhost:11434." >&2
  echo "  Arranca con: ollama serve" >&2
  exit 2
fi

if ! "$OLLAMA_BIN" list 2>/dev/null | grep -q "bge-m3"; then
  echo "==> Descargando embeddings bge-m3 (~570 MB, una vez)..."
  "$OLLAMA_BIN" pull bge-m3
fi

# 2. Preparar contexto del proyecto.
# This courseware folder may live inside a larger git root.
# Creamos .kg/.rag aquí antes de llamar a Fairlead para que resolve_context()
# no suba al root padre y contamine otro dataset.
if [ ! -f ".kgconfig" ]; then
  echo "ERROR: falta .kgconfig en $REPO_ROOT; no se ejecuta fairlead init para evitar usar el git root padre." >&2
  exit 4
fi
mkdir -p .kg .rag .memory/decisions .memory/plans

INDEX_ARGS=(--include "specs/**/*.json" --include "visual-paradigm-all-class-diagrams-export.json")
COGNIFY_TIMEOUT="${WIKIFORGE_COGNIFY_TIMEOUT:-300}"

if [ "${1:-}" = "--minimal" ]; then
  echo "==> Ingesta mínima: informe clic-a-clic + guía alumno + JSON canónicos..."
  PYTHONPATH="${WIKIFORGE_SRC:-}${WIKIFORGE_SRC:+:}${PYTHONPATH:-}" \
  WIKIFORGE_COGNIFY_TIMEOUT="$COGNIFY_TIMEOUT" \
  python3 - <<'PY'
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from wikiforge.paths import resolve_context
from wikiforge.runner import annotate_file, run_add, run_cognify

ctx = resolve_context()
root = ctx.root
files = [
    (root / "docs/knowledge-base/95-analisis-clic-a-clic-vp-afg.md", "doc"),
    (root / "docs/knowledge-base/96-guia-alumno-computer-use-vp-afg.md", "doc"),
    (root / "docs/knowledge-base/90-trazabilidad.md", "doc"),
    (root / "docs/knowledge-base/README.md", "doc"),
    (root / "specs/bdbol-afg-spec.json", "extra"),
    (root / "visual-paradigm-all-class-diagrams-export.json", "extra"),
]
missing = [str(path.relative_to(root)) for path, _ in files if not path.is_file()]
if missing:
    raise SystemExit(f"Faltan archivos para ingesta mínima: {missing}")

inputs = [annotate_file(path, root, kind) for path, kind in files]
print(f"[wikiforge minimal] root={root} dataset={ctx.dataset_id} files={len(inputs)}")
run_add(inputs, ctx.dataset_id)

timeout = float(os.environ.get("WIKIFORGE_COGNIFY_TIMEOUT", "300"))
print(f"[wikiforge minimal] cognify timeout={timeout:.0f}s")
run_cognify(ctx.dataset_id, timeout=timeout)

now = time.time()
state = {
    "dataset": ctx.dataset_id,
    "timestamp": datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
    "timestamp_unix": now,
    "mode": "minimal",
    "status": "cognify_attempted",
    "count": len(files),
    "files": sorted(str(path.relative_to(root)) for path, _ in files),
}
state_path = root / ".kg" / "last_attempt.json"
state_path.parent.mkdir(parents=True, exist_ok=True)
state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
print(f"[wikiforge minimal] state escrito en {state_path}")
PY
else

# 3. Index
if [ "${1:-}" = "--rebuild" ]; then
  echo "==> Ingesta completa desde cero..."
  $BIN index --rebuild "${INDEX_ARGS[@]}"
else
  echo "==> Ingesta incremental..."
  $BIN index "${INDEX_ARGS[@]}"
fi
fi

# 4. Status
echo ""
echo "==> Estado del proyecto:"
$BIN status

# 5. Smoke test
echo ""
echo "==> Smoke test con pregunta de ejemplo:"
SMOKE_OUTPUT="$($BIN ask "¿Cuántas clases persistentes tiene la BD del sistema BDBOL y por qué?" --type GRAPH_COMPLETION 2>&1)" || {
  echo "$SMOKE_OUTPUT"
  echo "ERROR: La pregunta falló. Verifica logs de cognee-mcp." >&2
  exit 5
}
echo "$SMOKE_OUTPUT"
if printf "%s\n" "$SMOKE_OUTPUT" | grep -Eqi "empty knowledge graph|Empty context|No se proporcionó contexto"; then
  echo "ERROR: La KB no recuperó contexto en el smoke test; no se marca como indexada." >&2
  rm -f .kg/last_index.json
  exit 6
fi

echo ""
echo "==> OK. La KB está indexada como dataset 'visual-paradigm-iweb-afg'."
echo "    Pregunta libremente con: $BIN ask \"<tu pregunta>\""
