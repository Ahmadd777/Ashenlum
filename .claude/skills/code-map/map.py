#!/usr/bin/env python3
"""Writes Docs/CODEMAP.md: one line per C# type, so Claude can find code without opening files.

Run from anywhere in the repo:  python .claude/skills/code-map/map.py
Standard library only. Reads Assets/, writes one markdown file, nothing else.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "Docs" / "CODEMAP.md"
SKIP = ("TextMesh Pro", "Plugins", "ThirdParty", "_Recovery")

NOISE = re.compile(r'//[^\n]*|/\*.*?\*/|@"(?:[^"]|"")*"|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])\'', re.S)
TYPE = re.compile(r'\b(class|interface|struct|enum)\s+(\w+)(?:\s*<[^>{]*>)?(?:\s*:\s*([^{]+?))?\s*(?:where[^{]*)?\{')
MEMBER = re.compile(r'\bpublic\s+(?:(?:static|virtual|override|abstract|sealed|async|readonly|const|new|event)\s+)*'
                    r'(?!class\b|interface\b|struct\b|enum\b)[\w<>\[\],.?]+(?:<[^;(){}=]*>)?\s+(\w+)\s*(\(|\{|=>|;|=)')


def blank(match):
    return "\n" * match.group(0).count("\n")


def block_end(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(text)


def types_in(path):
    text = NOISE.sub(blank, path.read_text(encoding="utf-8-sig", errors="replace"))
    found = []
    for m in TYPE.finditer(text):
        start = m.end() - 1
        found.append((m, start, block_end(text, start)))
    for m, start, end in found:
        body = list(text[start:end])
        for other, s, e in found:  # members of nested types belong to the nested type
            if start < s and e < end:
                body[other.start() - start:e - start + 1] = " " * (e - other.start() + 1)
        names = []
        for mm in MEMBER.finditer("".join(body)):
            name = mm.group(1) + ("()" if mm.group(2) == "(" else "")
            if name not in names:
                names.append(name)
        bases = " ".join((m.group(3) or "").split())
        yield m.group(1), m.group(2), bases, text.count("\n", 0, m.start()) + 1, names


def main():
    folders = {}
    for path in sorted((ROOT / "Assets").rglob("*.cs")):
        rel = path.relative_to(ROOT)
        if not any(part in SKIP for part in rel.parts):
            folders.setdefault(rel.parent.as_posix(), []).append(path)

    lines = ["# Code map (generated — do not edit; run `.claude/skills/code-map/map.py`)",
             "",
             "Grep this file for a name, then open only that file near that line.", ""]
    for folder, files in folders.items():
        lines.append(f"## {folder}")
        for path in files:
            for kind, name, bases, line, names in types_in(path):
                head = f"- {name}" + (f" : {bases}" if bases else "") + ("" if kind == "class" else f" ({kind})")
                members = f" — {', '.join(names)}" if names else ""
                lines.append(f"{head} [{path.name}:{line}]{members}")
        lines.append("")

    for title, pattern in (("Scenes", "*.unity"), ("Prefabs", "*.prefab")):
        found = [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "Assets").rglob(pattern))
                 if not any(part in SKIP for part in p.parts)]
        lines += [f"## {title}"] + [f"- {p}" for p in found] + [""]

    OUT.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {len(lines)} lines")


if __name__ == "__main__":
    main()
