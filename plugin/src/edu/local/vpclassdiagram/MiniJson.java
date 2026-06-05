package edu.local.vpclassdiagram;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class MiniJson {
    private final String text;
    private int pos;

    private MiniJson(String text) {
        this.text = text;
    }

    public static Object parse(File file) throws IOException {
        FileInputStream in = new FileInputStream(file);
        try {
            byte[] data = new byte[(int) file.length()];
            int offset = 0;
            while (offset < data.length) {
                int read = in.read(data, offset, data.length - offset);
                if (read < 0) {
                    break;
                }
                offset += read;
            }
            return parse(new String(data, 0, offset, StandardCharsets.UTF_8));
        } finally {
            in.close();
        }
    }

    public static Object parse(String text) {
        MiniJson parser = new MiniJson(text);
        Object value = parser.readValue();
        parser.skipWhitespace();
        if (!parser.isEnd()) {
            throw parser.error("Unexpected trailing content");
        }
        return value;
    }

    @SuppressWarnings("unchecked")
    public static Map<String, Object> asObject(Object value, String label) {
        if (!(value instanceof Map)) {
            throw new IllegalArgumentException(label + " must be a JSON object.");
        }
        return (Map<String, Object>) value;
    }

    public static Map<String, Object> optionalObject(Object value) {
        if (value == null) {
            return new LinkedHashMap<String, Object>();
        }
        return asObject(value, "value");
    }

    @SuppressWarnings("unchecked")
    public static List<Object> optionalList(Object value) {
        if (value == null) {
            return new ArrayList<Object>();
        }
        if (!(value instanceof List)) {
            throw new IllegalArgumentException("value must be a JSON array.");
        }
        return (List<Object>) value;
    }

    public static String string(Object value, String defaultValue) {
        if (value == null) {
            return defaultValue;
        }
        return String.valueOf(value);
    }

    public static int integer(Object value, int defaultValue) {
        if (value == null) {
            return defaultValue;
        }
        if (value instanceof Number) {
            return ((Number) value).intValue();
        }
        try {
            return Integer.parseInt(String.valueOf(value));
        } catch (NumberFormatException ex) {
            return defaultValue;
        }
    }

    private Object readValue() {
        skipWhitespace();
        if (isEnd()) {
            throw error("Unexpected end of JSON");
        }
        char ch = text.charAt(pos);
        if (ch == '{') {
            return readObject();
        }
        if (ch == '[') {
            return readArray();
        }
        if (ch == '"') {
            return readString();
        }
        if (ch == 't' || ch == 'f') {
            return readBoolean();
        }
        if (ch == 'n') {
            readNull();
            return null;
        }
        return readNumber();
    }

    private Map<String, Object> readObject() {
        expect('{');
        Map<String, Object> object = new LinkedHashMap<String, Object>();
        skipWhitespace();
        if (peek('}')) {
            pos++;
            return object;
        }
        while (true) {
            skipWhitespace();
            String key = readString();
            skipWhitespace();
            expect(':');
            Object value = readValue();
            object.put(key, value);
            skipWhitespace();
            if (peek('}')) {
                pos++;
                return object;
            }
            expect(',');
        }
    }

    private List<Object> readArray() {
        expect('[');
        List<Object> array = new ArrayList<Object>();
        skipWhitespace();
        if (peek(']')) {
            pos++;
            return array;
        }
        while (true) {
            array.add(readValue());
            skipWhitespace();
            if (peek(']')) {
                pos++;
                return array;
            }
            expect(',');
        }
    }

    private String readString() {
        expect('"');
        StringBuilder out = new StringBuilder();
        while (!isEnd()) {
            char ch = text.charAt(pos++);
            if (ch == '"') {
                return out.toString();
            }
            if (ch != '\\') {
                out.append(ch);
                continue;
            }
            if (isEnd()) {
                throw error("Unterminated escape sequence");
            }
            char esc = text.charAt(pos++);
            if (esc == '"' || esc == '\\' || esc == '/') {
                out.append(esc);
            } else if (esc == 'b') {
                out.append('\b');
            } else if (esc == 'f') {
                out.append('\f');
            } else if (esc == 'n') {
                out.append('\n');
            } else if (esc == 'r') {
                out.append('\r');
            } else if (esc == 't') {
                out.append('\t');
            } else if (esc == 'u') {
                out.append(readUnicode());
            } else {
                throw error("Unsupported escape: \\" + esc);
            }
        }
        throw error("Unterminated string");
    }

    private char readUnicode() {
        if (pos + 4 > text.length()) {
            throw error("Short unicode escape");
        }
        String hex = text.substring(pos, pos + 4);
        pos += 4;
        return (char) Integer.parseInt(hex, 16);
    }

    private Boolean readBoolean() {
        if (text.startsWith("true", pos)) {
            pos += 4;
            return Boolean.TRUE;
        }
        if (text.startsWith("false", pos)) {
            pos += 5;
            return Boolean.FALSE;
        }
        throw error("Invalid boolean");
    }

    private void readNull() {
        if (!text.startsWith("null", pos)) {
            throw error("Invalid null");
        }
        pos += 4;
    }

    private Number readNumber() {
        int start = pos;
        if (peek('-')) {
            pos++;
        }
        while (!isEnd() && Character.isDigit(text.charAt(pos))) {
            pos++;
        }
        boolean decimal = false;
        if (!isEnd() && text.charAt(pos) == '.') {
            decimal = true;
            pos++;
            while (!isEnd() && Character.isDigit(text.charAt(pos))) {
                pos++;
            }
        }
        if (!isEnd() && (text.charAt(pos) == 'e' || text.charAt(pos) == 'E')) {
            decimal = true;
            pos++;
            if (!isEnd() && (text.charAt(pos) == '+' || text.charAt(pos) == '-')) {
                pos++;
            }
            while (!isEnd() && Character.isDigit(text.charAt(pos))) {
                pos++;
            }
        }
        String raw = text.substring(start, pos);
        if (raw.isEmpty() || "-".equals(raw)) {
            throw error("Invalid number");
        }
        if (decimal) {
            return Double.valueOf(raw);
        }
        return Long.valueOf(raw);
    }

    private void skipWhitespace() {
        while (!isEnd() && Character.isWhitespace(text.charAt(pos))) {
            pos++;
        }
    }

    private void expect(char expected) {
        skipWhitespace();
        if (isEnd() || text.charAt(pos) != expected) {
            throw error("Expected '" + expected + "'");
        }
        pos++;
    }

    private boolean peek(char expected) {
        return !isEnd() && text.charAt(pos) == expected;
    }

    private boolean isEnd() {
        return pos >= text.length();
    }

    private IllegalArgumentException error(String message) {
        return new IllegalArgumentException(message + " at JSON offset " + pos);
    }
}

