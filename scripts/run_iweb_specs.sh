#!/bin/sh
set -eu

if [ "$#" -lt 2 ]; then
  echo "Usage: scripts/run_iweb_specs.sh /path/project.vpp /path/spec1.json [/path/spec2.json ...]" >&2
  exit 2
fi

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PROJECT=$1
shift
VP_IMPORT_DELAY=${VP_IMPORT_DELAY:-8}

for SPEC in "$@"; do
  "$ROOT/scripts/run_plugin.sh" "$PROJECT" "$SPEC"
  sleep "$VP_IMPORT_DELAY"
done
