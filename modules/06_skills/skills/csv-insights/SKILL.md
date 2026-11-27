---
name: csv-insights
description: Analyse CSV/tabular data and write a short insight report (row counts, column stats, notable trends, data-quality issues). Use when the user provides CSV content or asks for statistics or trends from a table.
---
# CSV insights

1. State the shape: rows x columns, column names and inferred types.
2. For numeric columns: min, max, mean. Use the calculator tool if available; never
   do arithmetic in your head.
3. Flag data-quality issues: blanks, duplicates, obviously wrong values.
4. Give at most 3 insights, each one sentence, most important first.

Report template: `templates/report.md`.
