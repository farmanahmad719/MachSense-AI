"""Static checks for completed working notebooks from 05 onward."""
import ast
import hashlib
import json
import re
import tokenize
from io import StringIO
from pathlib import Path

import nbformat

from scripts.notebook_history import AUDIT, ROOT, digest

BANNED = re.compile(
    r"\b(interview|codex|tutorial|mathematical derivation|system prompt|"
    r"user prompt|assistant prompt|as an ai|ignore previous instructions)\b|"
    r"(?im:^\s*(?:#+\s*)?(?:prompt|question|answer|Q\d*|A\d*)\s*:)", re.I
)


def record(index, cell):
    def sha(text):
        return hashlib.sha256(text.encode()).hexdigest()
    return dict(index=index, id=cell.get("id"), execution_count=cell["execution_count"],
                source=sha("".join(cell["source"])),
                outputs=sha(json.dumps(cell["outputs"], sort_keys=True)))


def validate(doc, protected=None):
    cells = doc["cells"]
    ids = {c.get("id") for c in cells}
    if not all(ids) or len(ids) != len(cells):
        raise ValueError("Missing or duplicate cell ID")
    nbformat.validate(nbformat.from_dict(doc))
    if len(cells) < 3:
        raise ValueError("Missing implementation")
    for cell, title in [(cells[0], "Goal"), (cells[-1], "Final Conclusion")]:
        text = "".join(cell["source"]).strip()
        if (cell["cell_type"] != "markdown" or not text.startswith("# " + title + "\n")
                or not text.split("\n", 1)[1].strip() or BANNED.search(text)
                or re.search(r"\n\s*#", text)):
            raise ValueError(title)
    records = []
    for i, cell in enumerate(cells[1:-1], 1):
        if cell["cell_type"] != "code":
            raise ValueError(f"Non-code cell {i}")
        src = "".join(cell["source"])
        tree = ast.parse(src)
        compile(tree, cell["id"], "exec")
        comments = [t.string for t in tokenize.generate_tokens(StringIO(src).readline)
                    if t.type == tokenize.COMMENT]
        if not tree.body or BANNED.search(src) or len(" ".join(comments).split()) > 120:
            raise ValueError(f"Narrative cell {i}")
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if len(node.value.split()) > 40 or re.search(r"(?im)^\s*(?:Q|A|Question|Answer):", node.value):
                    raise ValueError(f"Narrative string in {i}")
            if node in tree.body and isinstance(node, ast.Expr) and isinstance(node.value, (ast.Constant, ast.JoinedStr)):
                raise ValueError(f"Standalone literal in {i}")
            if isinstance(node, ast.Call):
                func = ast.unparse(node.func).split(".")[-1]
                if func == "Markdown":
                    raise ValueError(f"Embedded explanation in {i}")
        for output in cell["outputs"]:
            texts = [output.get("text", ""), output.get("traceback", [])]
            texts.extend(v for k, v in output.get("data", {}).items() if k.startswith("text/"))
            if any(BANNED.search("".join(t)) for t in texts):
                raise ValueError(f"Narrative output in {i}")
        records.append(record(i, cell))
    if protected is not None and records != protected:
        raise ValueError("Protected code, order, ID, execution count or outputs changed")


def main():
    manifest = json.loads((AUDIT / "working.json").read_bytes())
    paths = {ROOT / name for name in manifest}
    for path in (ROOT / "notebooks").glob("*.ipynb"):
        match = re.match(r"(\d+)_", path.name)
        if match and int(match[1]) >= 5 and path.stat().st_size:
            paths.add(path)
    for path in sorted(paths):
        name = path.relative_to(ROOT).as_posix()
        doc = json.loads(path.read_bytes())
        if name not in manifest and doc.get("cells") == []:
            continue
        sealed = manifest.get(name, {})
        validate(doc, sealed.get("code"))
        if sealed and digest(path) != sealed["sha256"]:
            raise ValueError(f"Working manifest mismatch for {name}")
        print(name, len(doc["cells"]), "cells verified")


if __name__ == "__main__":
    main()
