#!/bin/sh
set -eu

if [ "$#" -ne 2 ]; then
  echo "Usage: scripts/run_plugin.sh /path/project.vpp /path/ClassDiagramSpec.json" >&2
  exit 2
fi

VP_APP=${VP_APP:-"/Applications/Visual Paradigm.app"}
APP_HOME="$VP_APP/Contents/Resources/app"
APP_BIN="$APP_HOME/bin"
JAVA="$VP_APP/Contents/Resources/jre.bundle/Contents/Home/bin/java"
PROJECT=$1
SPEC=$2

if [ ! -x "$JAVA" ]; then
  echo "Bundled Java not found: $JAVA" >&2
  exit 1
fi

cd "$APP_BIN"
"$JAVA" \
  -Xms256m \
  -Xmx768m \
  -Djava.awt.headless=${HEADLESS:-false} \
  -cp ".:../lib/*:../ormlib/*" \
  com.vp.cmd.Plugin \
  -project "$PROJECT" \
  -pluginid "ai.uml.classdiagram.importer" \
  -pluginargs "$SPEC"
