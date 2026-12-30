"""Execute only the new Notebook 06 cells, preserving prior outputs."""

import json


from scripts.forecast_ranking import ROOT

file = ROOT / "notebooks/06_failure_prediction.ipynb"
nb = json.loads(file.read_bytes())
cells = nb["cells"]


def add(kind, key, source):
    if any(c["id"] == key for c in cells):
        return
    c = dict(cell_type=kind, id=key, metadata={}, source=source.splitlines(True))
    if kind == "code":
        c.update(outputs=[], execution_count=None)
    cells.append(c)


def save():
    file.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf8")


if __name__ == "__main__":
    import nbformat
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output

    shell = InteractiveShell.instance()
    start = next(i for i, c in enumerate(cells) if c["id"] == "ranking-design")
    count = max(c.get("execution_count") or 0 for c in cells[:start])
    for cell in cells[start:]:
        if cell["cell_type"] != "code":
            continue
        with capture_output() as captured:
            result = shell.run_cell("".join(cell["source"]))
        result.raise_error()
        outputs = []
        for channel in ("stdout", "stderr"):
            content = getattr(captured, channel)
            if content:
                outputs.append(
                    dict(output_type="stream", name=channel, text=content.splitlines(True))
                )
        for output in captured.outputs:
            outputs.append(
                dict(output_type="display_data", metadata=output.metadata, data=output.data)
            )
        if cell["id"].startswith("rank-plot-"):
            assert any("image/png" in o.get("data", {}) for o in outputs)
        count += 1
        cell.update(execution_count=count, outputs=outputs)
        print(cell["id"], "verified", flush=True)
    nbformat.validate(nbformat.from_dict(nb))
    save()
