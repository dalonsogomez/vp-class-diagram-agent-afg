#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
VP_APP=${VP_APP:-"/Applications/Visual Paradigm.app"}
VP_PLUGIN_DIR=${VP_PLUGIN_DIR:-"$HOME/Library/Application Support/VisualParadigm/plugins"}
PLUGIN_ID="vp-class-diagram-importer"
SOURCE="$ROOT/build/$PLUGIN_ID"
TARGET="$VP_PLUGIN_DIR/$PLUGIN_ID"
STAMP=$(date +%Y%m%d%H%M%S)
STAGING="$VP_PLUGIN_DIR/$PLUGIN_ID.new.$STAMP"
BACKUP="$VP_PLUGIN_DIR/$PLUGIN_ID.backup.$STAMP"

if [ ! -d "$SOURCE" ]; then
  echo "Plugin build missing. Run scripts/build_plugin.sh first." >&2
  exit 1
fi

mkdir -p "$VP_PLUGIN_DIR"
cp -R "$SOURCE" "$STAGING"
if [ -e "$TARGET" ]; then
  mv "$TARGET" "$BACKUP"
  echo "Previous plugin moved to: $BACKUP"
fi
mv "$STAGING" "$TARGET"
echo "Installed plugin to: $TARGET"
echo "Restart Visual Paradigm before using the menu action."
