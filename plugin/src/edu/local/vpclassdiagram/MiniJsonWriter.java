package edu.local.vpclassdiagram;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

public final class MiniJsonWriter {
    private MiniJsonWriter() {
    }

    public static void write(File file, Object value) throws IOException {
        File parent = file.getParentFile();
        if (parent != null) {
            parent.mkdirs();
        }
        FileOutputStream out = new FileOutputStream(file);
        try {
            out.write(toJson(value).getBytes(StandardCharsets.UTF_8));
            out.write('\n');
        } finally {
            out.close();
        }
    }

    public static String toJson(Object value) {
        StringBuilder out = new StringBuilder();
        writeValue(out, value, 0);
        return out.toString();
    }

    @SuppressWarnings("unchecked")
    private static void writeValue(StringBuilder out, Object value, int indent) {
        if (value == null) {
            out.append("null");
        } else if (value instanceof String) {
            out.append('"').append(escape((String) value)).append('"');
        } else if (value instanceof Number || value instanceof Boolean) {
            out.append(String.valueOf(value));
        } else if (value instanceof Map) {
            writeObject(out, (Map<String, Object>) value, indent);
        } else if (value instanceof List) {
            writeArray(out, (List<Object>) value, indent);
        } else {
            out.append('"').append(escape(String.valueOf(value))).append('"');
        }
    }

    private static void writeObject(StringBuilder out, Map<String, Object> map, int indent) {
        out.append('{');
        if (!map.isEmpty()) {
            out.append('\n');
        }
        Iterator<Map.Entry<String, Object>> iterator = map.entrySet().iterator();
        while (iterator.hasNext()) {
            Map.Entry<String, Object> entry = iterator.next();
            indent(out, indent + 2);
            out.append('"').append(escape(entry.getKey())).append("\": ");
            writeValue(out, entry.getValue(), indent + 2);
            if (iterator.hasNext()) {
                out.append(',');
            }
            out.append('\n');
        }
        if (!map.isEmpty()) {
            indent(out, indent);
        }
        out.append('}');
    }

    private static void writeArray(StringBuilder out, List<Object> values, int indent) {
        out.append('[');
        if (!values.isEmpty()) {
            out.append('\n');
        }
        for (int i = 0; i < values.size(); i++) {
            indent(out, indent + 2);
            writeValue(out, values.get(i), indent + 2);
            if (i < values.size() - 1) {
                out.append(',');
            }
            out.append('\n');
        }
        if (!values.isEmpty()) {
            indent(out, indent);
        }
        out.append(']');
    }

    private static void indent(StringBuilder out, int spaces) {
        for (int i = 0; i < spaces; i++) {
            out.append(' ');
        }
    }

    private static String escape(String value) {
        StringBuilder out = new StringBuilder();
        for (int i = 0; i < value.length(); i++) {
            char ch = value.charAt(i);
            switch (ch) {
                case '"':
                    out.append("\\\"");
                    break;
                case '\\':
                    out.append("\\\\");
                    break;
                case '\b':
                    out.append("\\b");
                    break;
                case '\f':
                    out.append("\\f");
                    break;
                case '\n':
                    out.append("\\n");
                    break;
                case '\r':
                    out.append("\\r");
                    break;
                case '\t':
                    out.append("\\t");
                    break;
                default:
                    if (ch < 0x20) {
                        String hex = Integer.toHexString(ch);
                        out.append("\\u");
                        for (int j = hex.length(); j < 4; j++) {
                            out.append('0');
                        }
                        out.append(hex);
                    } else {
                        out.append(ch);
                    }
            }
        }
        return out.toString();
    }
}
