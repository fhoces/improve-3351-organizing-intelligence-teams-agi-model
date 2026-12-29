# Organizing Intelligence (Imas, Koh and Legg, 2026): code written from the paper

The report is at [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/model.py`: the firm technology of Section 2.1, the full marginal product of Appendix E.2, the best pure-AI firm, the human recipe with
  fractional activity (with and without the staffing bound of Appendix E.1), wages and the entry search.
- `code/run_all.py`: the human-only benchmark, the minimal-AGI snapshot in two readings (prefix `bounded_` for the one with the staffing
  bound), the niche market and the between-firm threshold; then the checks.
- `inputs/`: the values typed from the paper, with their place, and `SOURCES.tsv`.
- `test/`: printed targets and the match rule (`check_targets.py`), formula tests, six planted errors (`planted.py`) and the diagnostics of
  the coordinator wage (`diagnostics.py`).
- `out/`: our results, checks, choices, planted errors and diagnostics. `log/frozen.txt`: the note written before the first run, with the
  lines added after it; `log/run1.txt`: the checks of the first run.

Run from this folder: `python3 code/run_all.py inputs`.
