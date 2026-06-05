from __future__ import annotations

from pathlib import Path


PROMPT_PATH = Path("prompts/claude_iweb_class_diagram_prompt.md")


def export_claude_iweb_prompt(
    statement_text: str = "",
    process_name: str = "proceso indicado en el enunciado",
) -> dict[str, str]:
    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace("{{STATEMENT_TEXT}}", statement_text.strip() or "<pegar enunciado aqui>")
    prompt = prompt.replace("{{PROCESS_NAME}}", process_name.strip() or "proceso indicado en el enunciado")
    return {"path": str(PROMPT_PATH.resolve()), "prompt": prompt}
