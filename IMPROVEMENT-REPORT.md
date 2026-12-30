# Improvement report: Organizing Intelligence, the worked example solved from the printed formulas

| | |
|---|---|
| Study | Organizing Intelligence |
| Authors | Alex Imas, Andrew Koh, Shane Legg, 2026 |
| Version used | arXiv 2611.05417, version 1, 31 October 2026 (https://arxiv.org/abs/2611.05417) |
| Census score before | 2 of 6: a theoretical model stated in full, with its assumptions, the parameters of its worked example and the method of solution printed; the authors published none of the code or result files that the paper names |
| Census score after | 6 of 6: the worked example solved again by code of ours from the printed formulas and the authors' assumed values, and the main number matches; mark "the authors' assumptions as printed; our code" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 6.01 dollars at API list prices: 2.96 for the searches, the code and its checks and 3.05 for the second check and this repository |

## 1. Summary
The paper solves a worked example of an invented economy of 14 people and AI, but the scripts and result files it names are not published. This repository adds Python code that solves the minimal-AGI case of that example from the formulas and values printed in the paper. It gives a specialist wage of 2.90072 against the printed 2.90072 (Table 4), with all 14 people employed, and the human-only wages of 4.15 and 2.41 before AI. The coordinator wage missed in the reading fixed before the run (1.36812 against 1.29801); it matches only in a second reading, added after the run, that applies a staffing bound printed in Appendix E.1.

## 2. What the authors published
The paper only. Its Appendix E.6 and Table 3 name scripts and result files (for example a file of the four regime snapshots behind Table 4), but none of them is in the arXiv source or on the authors' pages. The census project looked on 26 December 2026 (arXiv page and source, the publisher's essay page, the three authors' pages, GitHub, Zenodo, a catalogue of data deposits; an OSF page refused the script). On 29 December 2026 it looked again: the arXiv page still lists version 1 only and no ancillary files; a GitHub search by title and by the authors' names found no repository of the authors; a catalogue search of data deposits found none; the first author's personal page links only to the paper.

## 3. What was improved
`code/model.py` writes the firm technology of Section 2.1 (competence as the harmonic mean of mean task skills, output per worker with the division-of-work, coordination and attention terms), the full marginal product of an added worker (Appendix E.2), and the best size of a pure-AI firm found by numerical search. `code/run_all.py` then solves the example in the deep-market limit. The deep-market price is the unit cost of the best pure-AI firm. Each person takes the outside option of 1/4, works at a small share inside AI firms, or works in a human firm whose recipe and activity weight are chosen to maximize surplus. Wages are the price times the marginal product where each kind works; in the second reading, a kind whose staffing bound binds is paid what is left of the firm's revenue after the others are paid (the boundary condition of Appendix E.2). An entry search then looks for any firm that would earn a profit at those wages. The same code solves the human-only economy before AI and the threshold of the between-firm displacement path (Appendix E.5).

All values come from two input files typed from the paper (Table 1 and the parameters of Section 2.1). The AI profile of the minimal-AGI case is computed from Table 1 as the mean over the 14 people.

## 4. How it was checked
The rule was fixed in writing before the first run: within 4 percent and, because a wrong variant lies inside that band, rounding to the printed digits.

| Number | Ours | Paper | Result |
|---|---|---|---|
| Specialist wage, minimal AGI (main) | 2.900722 | 2.90072 (Table 4) | match |
| People employed, minimal AGI | 12 specialists, 2 coordinators | 12 and 2 (Table 4) | match |
| Specialist and coordinator wages before AI | 4.1477, 2.4102 | 4.15, 2.41 (Section 2.2) | match |
| Marginal products at size seven before AI | 13.828, 8.034 | 13.828, 8.034 (E.3) | match |
| AI firm size, output per copy, unit cost | 7.00654, 4.94775, 0.202112 | same (E.4) | match |
| Niche output, prices, AI activity | 65.259, 0.202112, 1.88246 | same (Table 4, E.4) | match |
| Coordination where specialists leave (runner-up) | 0.85210100 | 0.85210100 (E.5) | match |
| Coordinator wage, minimal AGI | 1.36812 | 1.29801 (Table 4) | miss in the reading fixed before the run |

The coordinator wage missed in the reading fixed before the run. That reading let a human firm hold more coordinators than exist (4.3 per firm at a fractional activity of 0.46). Appendix E.1 rules this out: a complete firm must fit within the supply of each kind. With that bound, found after the run and reported apart, the coordinator wage is 1.29801 and the specialist wage stays 2.90072. In that reading the human firm employs 5.135926 specialists against the printed 5.13592. This is inside the 4 percent band but does not round to the printed fifth decimal.

Other checks: the printed marginal-product formula agrees with finite differences of output (largest gap 5e-9). The numerical best size and scale factor agree with the closed forms of Section 2.1. The entry search finds no profitable firm at our wages (largest gain per input below 1e-8; the paper reports below 1e-10). It does find one when the specialist wage is set too low. Three planted errors were each caught by the checks: a marginal product without its coordination term, an entry search limited to pure-AI firms, and population means taken over the three roles instead of the 14 people. A run from a clean copy gave identical results.

A second check by a new agent solved the example again with its own code and a different method (the coordinators' rent as the largest surplus per coordinator over all firm recipes, and a 40-digit root of the first-order condition). It found the same numbers: specialist wage 2.9007222, coordinator wage 1.2980087 with the bound and 1.368124 without it, 5.1359265 specialists in the human firm. It agreed that the bound is the paper's reading: Appendix E.1 and E.2 both say a complete firm must fit within the supply of each kind. The specialist wage does not depend on the bound (2.90072214 without it, 2.90072212 with it). The second check planted three more errors that the first tests let pass with a clean exit: a staffing bound read from the wrong supply, a bound kind paid its marginal product instead of the residual, and an entry search whose entrants never hire coordinators. It added checks that the human firm breaks even and fits within supplies, a test that the entry search finds profit when coordinators are underpaid, and made the second reading's wages decide the exit code. All six planted errors are now caught. No number moved.

## 5. What it does not do
It solves the minimal-AGI snapshot and the human-only benchmark, not the other three AI regimes of Table 4 or the displacement paths beyond the one threshold. It does not prove that the allocation is the only equilibrium, and the entry search is numerical, as in the paper. Once it is known that some specialists work inside AI firms, the specialist wage is a one-line formula of the authors' assumed values (five over AI competence plus a coordination term). The code finds that allocation by optimization rather than assuming it, and the coordinator wage needs the full solution. The numbers describe an invented economy; the authors say these scenarios are not forecasts.

## 6. Choices the paper does not state
The solver and its settings are not printed. Ours: a bounded scalar search for the best AI firm size (tolerance 1e-12), SLSQP with 40 fixed starts for the human recipe, and 200 starts for the entry search with a pass below 1e-6. One finite human recipe is optimized; the entry search tests whether any other recipe would pay. The full list, with the place in the paper of each choice, is in `out/choices.tsv`.

## 7. How to get the data
No data are used. Every value is an assumption of the authors, printed in the paper (Table 1, Section 2.1, Appendix E). The two input files were typed from the paper; `inputs/SOURCES.tsv` gives the place of each.

## 8. How to run it
Python 3.11 with NumPy 1.26 and SciPy 1.13. From the folder `improved/`:

    python3 code/run_all.py inputs      # solves the example, writes out/results.tsv, out/choices.tsv and out/checks.txt (a few seconds)
    python3 test/planted.py inputs      # the six planted errors, each must fail the checks (about half a minute)
    python3 test/diagnostics.py inputs  # the diagnostics of the coordinator wage

The first command exits with an error when the main number misses, a formula test fails, or the wages of the reading with the staffing bound miss.

## 9. Files
`improved/code/`: `model.py` (the firm technology, marginal products, best AI firm, the human recipe with and without the staffing bound, wages and entry search) and `run_all.py` (the whole run). `improved/inputs/`: the two input files typed from the paper (`table1.tsv`, `parameters.tsv`) and `SOURCES.tsv`. `improved/test/`: the printed targets and the match rule (`check_targets.py`), formula tests, planted errors and diagnostics. `improved/out/`: results, checks, choices, planted errors and diagnostics. `improved/log/`: the note written before the first run (`frozen.txt`) and the checks of the first run (`run1.txt`).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.
