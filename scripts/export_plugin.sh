#!/bin/sh
set -eu

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
  echo "Usage: scripts/export_plugin.sh /path/project.vpp /path/export.json [diagram_name]" >&2
  exit 2
fi

VP_APP=${VP_APP:-"/Applications/Visual Paradigm.app"}
APP_HOME="$VP_APP/Contents/Resources/app"
APP_BIN="$APP_HOME/bin"
JAVA="$VP_APP/Contents/Resources/jre.bundle/Contents/Home/bin/java"
PROJECT=$1
EXPORT_JSON=$2
DIAGRAM_NAME=${3:-}

if [ ! -x "$JAVA" ]; then
  echo "Bundled Java not found: $JAVA" >&2
  exit 1
fi

cd "$APP_BIN"
if [ -n "$DIAGRAM_NAME" ]; then
  "$JAVA" \
    -Xms256m \
    -Xmx768m \
    -Djava.awt.headless=${HEADLESS:-false} \
    -cp ".:../lib/*:../ormlib/*" \
    com.vp.cmd.Plugin \
    -project "$PROJECT" \
    -pluginid "ai.uml.classdiagram.importer" \
    -pluginargs "--export=$EXPORT_JSON" "--scope=all" "--diagram=$DIAGRAM_NAME"
else
  "$JAVA" \
    -Xms256m \
    -Xmx768m \
    -Djava.awt.headless=${HEADLESS:-false} \
    -cp ".:../lib/*:../ormlib/*" \
    com.vp.cmd.Plugin \
    -project "$PROJECT" \
    -pluginid "ai.uml.classdiagram.importer" \
    -pluginargs "--export=$EXPORT_JSON" "--scope=all"
fi
