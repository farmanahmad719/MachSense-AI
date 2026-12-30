### Permanent Notebook Formatting Policy

Every completed working notebook must contain exactly two Markdown cells:

1. Goal — first cell.
2. Final Conclusion — last cell.

Every intermediate cell must be executable Python code.

Use concise technical comments to organize code.

Never insert interview questions, answers, prompts, theoretical tutorials, mathematical derivations or lengthy documentation into notebooks.

Keep educational material, detailed mathematical explanations, implementation reports and interview preparation in separate Markdown documentation files.

Preserve actual code, tables, graphs, validation checks and experimental evidence.

When extending an existing notebook, insert new implementation cells before its final conclusion and update that conclusion using verified results.

Do not modify immutable historical archives.

Apply this policy to Notebook 05, Notebook 06, Notebook 07, Notebook 08 and every subsequent working notebook.

### Permanent repository and documentation policy

Apply these rules to all future notebook stages and engineering tasks.

- Keep the root limited to essential project files and existing evidence required at its historical path. Never create new CODEX-generated reports in the root.
- Place technical reports in the appropriate `docs/reports/` subdirectory. Store machine-readable experimental results and plots in `reports/`.
- Place verification documentation in `docs/audits/` and research plans in `docs/research/`.
- Keep historical evidence in the established `archive/` and `audit/` directories. Never overwrite frozen experimental evidence. Preserve reproducibility, original digests, path mappings and line endings.
- Keep personal learning and interview preparation material under ignored `study_material/`.
- Maintain one canonical working notebook per pipeline stage. Follow the two-Markdown-cell policy above from Notebook 05 onward.
- Do not commit or push without explicit authorization.
