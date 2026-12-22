---
name: code-map
description: Use before searching or reading Ashenlum's code ("where is", "how does X work", any change to existing code), and after adding, renaming or removing classes or public members.
---

# Code map

`Docs/CODEMAP.md` lists every C# type with its base types, file, line and public members.

1. **Find before reading.** `grep -i "<name>" Docs/CODEMAP.md`. Do not read the whole map.
2. Open only the files it points to, and only the part you need.
3. The map shows names, not behaviour. Read the code before you change it.
4. After adding, renaming or removing a type or public member, rebuild it and commit it
   with the change: `python .claude/skills/code-map/map.py`
   (no Python: edit the affected lines by hand).
