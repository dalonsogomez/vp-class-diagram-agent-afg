# Visual Paradigm CLI Reference

## Default macOS Paths

Visual Paradigm scripts normally live here:

```text
/Applications/Visual Paradigm.app/Contents/Resources/app/scripts
```

Some macOS installs are named with a suffix such as `Visual Paradigm 2.app`. The wrapper searches `/Applications/Visual Paradigm*.app` automatically when the default path is absent.

The skill uses these scripts:

```bash
sh ImportXML.sh -project output/Project.vpp -file output/xml/project.xml
sh ExportDiagramImage.sh -project output/Project.vpp -out output/images -diagram "*" -type png
```

Run them with the working directory set to the `scripts` directory. The shipped `.sh` files may not be executable, so invoking them with `sh` is more reliable than executing the file directly.

## Java Requirement

If the CLI prints a message such as "Unable to locate a Java Runtime", install a Java Runtime or configure Visual Paradigm's bundled runtime. The wrapper script reports this as a setup failure and leaves the generated XML/spec in place.

## Expected Build Artifacts

For a successful build:

```text
build/
  Project.vpp
  spec.normalized.json
  xml/project.xml
  images/*.png
  validation.json
```

## Manual Fallback

If the CLI cannot run:

1. Open Visual Paradigm.
2. Create or open a blank project.
3. Use the XML import command documented by VP, or run `ImportXML.sh` once Java is available.
4. Open the two generated Class Diagrams.
5. Export each diagram as PNG/PDF.

Do not replace this with manual drawing unless the user explicitly accepts a non-automated fallback.
