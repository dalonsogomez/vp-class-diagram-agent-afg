package edu.local.vpclassdiagram;

import com.vp.plugin.VPPlugin;
import com.vp.plugin.VPPluginCommandLineSupport;
import com.vp.plugin.VPPluginInfo;

import java.io.File;

public class VpClassDiagramPlugin implements VPPlugin, VPPluginCommandLineSupport {
    private static File pluginDir;

    @Override
    public void loaded(VPPluginInfo pluginInfo) {
        pluginDir = pluginInfo.getPluginDir();
    }

    @Override
    public void unloaded() {
    }

    @Override
    public void invoke(String[] args) {
        try {
            System.err.println("AI ClassDiagramSpec plugin invoked.");
            CommandLineArgs parsed = parseArgs(args);
            if (parsed.exportFile != null) {
                System.err.println("Exporting class diagram JSON to: " + parsed.exportFile.getAbsolutePath());
                ClassDiagramExporter exporter = new ClassDiagramExporter();
                exporter.export(parsed.exportFile, parsed.scope, parsed.diagramName);
            } else {
                File spec = parsed.specFile;
                if (spec == null) {
                    throw new IllegalArgumentException("Missing ClassDiagramSpec path in -pluginargs.");
                }
                System.err.println("Importing ClassDiagramSpec: " + spec.getAbsolutePath());
                ClassDiagramImporter importer = new ClassDiagramImporter();
                importer.importSpec(spec, true, true);
            }
            System.err.println("AI ClassDiagramSpec plugin finished.");
            System.exit(0);
        } catch (Exception ex) {
            ex.printStackTrace(System.err);
            System.err.println("AI ClassDiagramSpec plugin failed.");
            System.exit(1);
        }
    }

    public static File getPluginDir() {
        return pluginDir;
    }

    private CommandLineArgs parseArgs(String[] args) {
        if (args == null || args.length == 0) {
            throw new IllegalArgumentException("Missing ClassDiagramSpec path in -pluginargs.");
        }
        CommandLineArgs parsed = new CommandLineArgs();
        StringBuilder positionalSpec = new StringBuilder();
        for (String arg : args) {
            if (arg == null || arg.trim().isEmpty()) {
                continue;
            }
            String value = arg.trim();
            if (value.startsWith("--export=")) {
                parsed.exportFile = new File(value.substring("--export=".length()));
                continue;
            }
            if (value.startsWith("export=")) {
                parsed.exportFile = new File(value.substring("export=".length()));
                continue;
            }
            if (value.startsWith("--scope=")) {
                parsed.scope = value.substring("--scope=".length());
                continue;
            }
            if (value.startsWith("scope=")) {
                parsed.scope = value.substring("scope=".length());
                continue;
            }
            if (value.startsWith("--diagram=")) {
                parsed.diagramName = value.substring("--diagram=".length());
                continue;
            }
            if (value.startsWith("diagram=")) {
                parsed.diagramName = value.substring("diagram=".length());
                continue;
            }
            if (value.startsWith("--spec=")) {
                parsed.specFile = new File(value.substring("--spec=".length()));
                continue;
            }
            if (value.startsWith("spec=")) {
                parsed.specFile = new File(value.substring("spec=".length()));
                continue;
            }
            if (!value.startsWith("-")) {
                if (positionalSpec.length() > 0) {
                    positionalSpec.append(' ');
                }
                positionalSpec.append(value);
            }
        }
        if (positionalSpec.length() > 0) {
            parsed.specFile = new File(positionalSpec.toString());
        }
        return parsed;
    }

    private static class CommandLineArgs {
        private File specFile;
        private File exportFile;
        private String scope = "all";
        private String diagramName = "";
    }
}
