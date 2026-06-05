#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
VP_APP=${VP_APP:-"/Applications/Visual Paradigm.app"}
JAVA_HOME="$VP_APP/Contents/Resources/jre.bundle/Contents/Home"
JAVAC="$JAVA_HOME/bin/javac"
OPENAPI="$VP_APP/Contents/Resources/app/lib/openapi.jar"
BUILD="$ROOT/build"
OPENAPI_CLASSES="$BUILD/openapi-classes"
PLUGIN_BUILD="$BUILD/vp-class-diagram-importer"

if [ ! -x "$JAVAC" ]; then
  echo "javac not found: $JAVAC" >&2
  exit 1
fi

if [ ! -f "$OPENAPI" ]; then
  echo "openapi.jar not found: $OPENAPI" >&2
  exit 1
fi

rm -rf "$OPENAPI_CLASSES" "$PLUGIN_BUILD"
mkdir -p "$OPENAPI_CLASSES" "$PLUGIN_BUILD/classes"
unzip -q "$OPENAPI" -d "$OPENAPI_CLASSES"
find "$ROOT/plugin/src" -name '*.java' | sort > "$BUILD/plugin-sources.txt"
"$JAVAC" -encoding UTF-8 -cp "$OPENAPI_CLASSES" -d "$PLUGIN_BUILD/classes" @"$BUILD/plugin-sources.txt"
cp "$ROOT/plugin/plugin.xml" "$PLUGIN_BUILD/plugin.xml"

echo "Built plugin: $PLUGIN_BUILD"

