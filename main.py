from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterable

import yaml

def create_string_from_yaml_files(
    yaml_files: list[str] | str,
    output_structure: str,
    include_key_names: bool = True,
    *,
    strict: bool = True,
    separator: str = "\n\n---\n\n",
) -> str:
    """
    Render Markdown from a list of YAML files (or a single directory path) using a f-string style ``{key}`` template.

    You provide a template string (``output_structure``) containing placeholders
    like ``{title}`` and ``{includes}``. This function loads each YAML file as a
    ``dict`` and substitutes each placeholder with the YAML value:

    - Scalar values (strings/numbers/bools): substituted as text.
    - List values (e.g. ``includes: [..]``): substituted as Markdown bullet lines.
    - If ``include_key_names=True``:
        - scalar: renders as ``{key}: {value}`` (and uses a multi-line
          ``{key}:\\n  <value>`` form when the value contains newlines)
        - list: renders as ``{key}:\\n- item1\\n- item2`` (with bullet indentation
          matching the placeholder's line indentation).

    Missing-key behavior:
    - If ``strict=True`` (default), raises ``KeyError`` if any placeholder key is
      missing in *any* provided YAML file.

    Args:
        yaml_files: List of paths to YAML files, or a single path to a directory. When a directory is given, all ``*.yaml`` files in that directory are loaded in sorted order.
        output_structure: Template containing ``{identifier}`` placeholders.
        include_key_names: Whether to render ``key:`` labels when a placeholder is replaced.
        strict: Whether to raise on missing placeholder keys.
        separator: Separator inserted between rendered outputs for multiple YAML files.

    Returns:
        A single Markdown string containing the rendered output for all YAML files.
    """

    # Normalize: allow single path or directory
    if isinstance(yaml_files, str):
        p = Path(yaml_files)
        if p.is_dir():
            yaml_files = sorted(p.glob("*.yaml"))
            yaml_files = [str(x) for x in yaml_files]
        else:
            yaml_files = [yaml_files]

    placeholder_re = re.compile(r"{([A-Za-z_][A-Za-z0-9_]*)}")

    def _indent_before_match(template: str, match_start: int) -> str:
        # Use the whitespace indentation at the start of the line containing the placeholder.
        line_start = template.rfind("\n", 0, match_start) + 1
        prefix = template[line_start:match_start]
        m = re.match(r"[ \t]*", prefix)
        return m.group(0) if m else ""

    def _render_scalar(key: str, value: Any, indent: str) -> str:
        text = "" if value is None else str(value)
        if not include_key_names:
            return text

        if "\n" not in text:
            return f"{key}: {text}".rstrip()

        # Multi-line scalar: render as key: then indent each line.
        child_indent = indent + "    "
        lines = text.splitlines()
        return f"{key}:\n" + "\n".join(child_indent + ln for ln in lines)

    def _render_list(key: str, items: list[Any], indent: str) -> str:
        if not items:
            return f"{key}:\n" if include_key_names else ""

        # If include_key_names=False, the first rendered bullet is placed directly
        # where the placeholder was in the template. Any indentation that exists
        # *before* the placeholder is already part of the template line, so we
        # must not add it again to the first bullet.
        bullet_indent_first = "" if not include_key_names else indent
        bullet_indent_rest = indent

        # Render a list into Markdown bullet lines. If list items are themselves
        # lists, we recursively render them (best-effort) with deeper indentation.
        bullet_lines: list[str] = []
        for i, item in enumerate(items):
            if isinstance(item, list):
                nested = _render_list(key, item, indent + "  ")
                # For nested lists, the recursive call returns "key:" headers only
                # if include_key_names=True; in that case, drop the header to avoid
                # repeated key labels inside a list.
                if include_key_names:
                    nested_lines = nested.splitlines()
                    # drop the first line ("key:")
                    nested = "\n".join(nested_lines[1:]) if len(nested_lines) > 1 else ""
                if nested:
                    bullet_lines.append(nested)
                continue

            bullet_prefix = bullet_indent_first if i == 0 else bullet_indent_rest
            bullet_lines.append(bullet_prefix + f"- {str(item)}")

        if include_key_names:
            rendered_bullets = "\n".join(bullet_lines).rstrip()
            return f"{key}:\n{rendered_bullets}"

        return "\n".join(bullet_lines).rstrip()

    def _validate_placeholders(data: dict[str, Any], keys: Iterable[str], yaml_path: str) -> None:
        missing = [k for k in keys if k not in data]
        if missing:
            missing_str = ", ".join(missing)
            raise KeyError(f"Missing placeholder key(s) [{missing_str}] in YAML file: {yaml_path}")

    placeholder_keys = sorted(set(placeholder_re.findall(output_structure)))
    if not placeholder_keys:
        # No placeholders: return the template verbatim for all files.
        return separator.join(output_structure for _ in yaml_files)

    rendered_parts: list[str] = []
    for yaml_path in yaml_files:
        p = Path(yaml_path)
        with p.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if data is None:
            data = {}
        if not isinstance(data, dict):
            raise TypeError(f"YAML file must parse to a mapping/dict: {yaml_path}")

        if strict:
            _validate_placeholders(data, placeholder_keys, yaml_path)

        def _repl(match: re.Match[str]) -> str:
            key = match.group(1)
            if key not in data:
                # In non-strict mode, leave unresolved placeholders as-is.
                return match.group(0)
            indent = _indent_before_match(output_structure, match.start())
            value = data[key]
            if isinstance(value, list):
                return _render_list(key, value, indent)
            return _render_scalar(key, value, indent)

        rendered = placeholder_re.sub(_repl, output_structure)
        rendered_parts.append(rendered.rstrip())

    return separator.join(rendered_parts)
    