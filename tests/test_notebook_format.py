import unittest

import nbformat as nb

from scripts.validate_notebooks import record, validate


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.doc = nb.v4.new_notebook(cells=[
            nb.v4.new_markdown_cell("# Goal\n\nCheck addition."),
            nb.v4.new_code_cell("x = 2 + 3\nprint(x)", execution_count=1,
                                outputs=[nb.v4.new_output("stream", text="5\n")]),
            nb.v4.new_markdown_cell("# Final Conclusion\n\nThe sum was five."),
        ])
        self.cell = self.doc.cells[1]
        self.lock = [record(1, self.cell)]

    def test_valid(self):
        validate(self.doc, self.lock)

    def test_structure(self):
        for extra in [nb.v4.new_raw_cell("text"), nb.v4.new_markdown_cell("extra")]:
            with self.assertRaises(ValueError):
                validate(dict(self.doc, cells=[self.doc.cells[0], extra, *self.doc.cells[1:]]))
        for bad in ["", "# Goal", "# Overview\n\nContent", "# Goal\n\nInterview questions"]:
            self.doc.cells[0].source = bad
            with self.assertRaises(ValueError):
                validate(self.doc)

    def test_ids(self):
        self.cell.id = self.doc.cells[0].id
        with self.assertRaises(ValueError):
            validate(self.doc)
        del self.cell["id"]
        with self.assertRaises(ValueError):
            validate(self.doc)

    def test_narrative(self):
        for src in ['"""A long explanation"""', "# only comments", 'display(Markdown("notes"))',
                    'x = 1\n# Codex prompt', 'print("Q: why?")\n# Interview']:
            self.cell.source = src
            with self.assertRaises(ValueError):
                validate(self.doc)

    def test_protection(self):
        for key, value in [("source", "print(6)"), ("outputs", []),
                           ("execution_count", 2), ("id", "another")]:
            old = self.cell[key]
            self.cell[key] = value
            with self.assertRaises(ValueError):
                validate(self.doc, self.lock)
            self.cell[key] = old

    def test_output(self):
        self.cell.outputs[0].text = "Codex prompt"
        with self.assertRaises(ValueError):
            validate(self.doc)

    def test_invalid_python(self):
        self.cell.source = "if :"
        with self.assertRaises(SyntaxError):
            validate(self.doc)

    def test_disguised_prose(self):
        for src in ['print("Q: why?")', 'essay = "' + 'word ' * 45 + '"']:
            self.cell.source = src
            with self.assertRaises(ValueError):
                validate(self.doc)

    def test_reordering(self):
        other = nb.v4.new_code_cell("y = 2")
        self.doc.cells.insert(1, other)
        with self.assertRaises(ValueError):
            validate(self.doc, self.lock + [record(2, other)])
