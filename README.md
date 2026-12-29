# Improvement of "Organizing Intelligence" (Imas, Koh and Legg)

arXiv 2611.05417, version 1, 31 October 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that solves the minimal-AGI case of the paper's worked example (Section 2 and Appendix E): the best pure-AI firm, the
deep-market price, the firm of human coordinators and specialists, the wages of Table 4 and an entry search. It also solves the human-only
economy before AI and one threshold of the displacement path of Appendix E.5. Everything is in `improved/`. It holds none of the authors'
materials and no data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2611.05417 (version 1). The paper names scripts and result files, but the authors have not published
  them. Section 2 of the report lists the places searched.
- **Inputs**: none beyond the paper. The values of the example (Table 1, page 4; Section 2.1, pages 4 to 6; Appendix E) are the authors'
  assumptions, typed with their place in `improved/inputs/table1.tsv` and `improved/inputs/parameters.tsv`.

## Running

Python 3 with numpy and scipy. From `improved/`:

    python3 code/run_all.py inputs      # solves the example and runs the checks (a few seconds)
    python3 test/planted.py inputs      # planted errors that the checks must catch

It writes `out/results.tsv`, `out/choices.tsv` and `out/checks.txt`, and exits with an error if the main number or a required check fails.
