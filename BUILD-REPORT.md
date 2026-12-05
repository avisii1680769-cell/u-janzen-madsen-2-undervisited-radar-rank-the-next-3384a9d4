# Witnessed rebuild: results and limits

Rebuilt the Python 3.13 standard-library ranker from the supplied prose in this
session. No old runtime or test code was opened or reused. The old report was
read only for design/parameters. Official local dev grade at the first rebuild
commit: **100/100 points, 13/13 passed**, with byte-for-byte L1 regrade.
No GitHub repository was created; nothing was pushed, submitted or paid.

## Model and calibration

Active history excludes release padding. The median pairwise log1p-count slope
uses pairs at least two days apart and is clamped to [-0.2, 0.35]. A median
intercept limits the last-three-day mean to 1.5 times the fitted current level.
An adjacent jump above 3x caps growth at 0.02 and halves level. Positive growth
is discounted by min(1, (history_days-1)/7); fewer than three positive days abstain.
Thirty projected days use exp(slope*tau*(1-exp(-day/tau))), with tau=20.
Favorites/visits is clipped to [0.005, 0.15], session minutes to [2, 45]; both
quality ratios have power 0.3 relative to 0.06 and 15 minutes. Evidence is capped
at five positive days. Forecast/headroom is multiplied by exp(30*platform_drift),
where drift is the median daily log change between first/last four-day means
among complete-history games, including established ineligible games.
Score >= 0.8 selects at most ten ids, descending score then lexical id.
The score is a forecast ratio, not a calibrated probability.

Fresh calibration checked 756 tuples: tau [8,12,16,20], each quality power
[0,0.3,0.6], drift power [0,15,30], cutoff [0.5,0.65,0.8,1,1.2,1.5,1.8].
Selection prioritizes correct empty weeks, pass count, minimum score, mean score,
then lower mean absolute log forecast error. The selected tuple remains
**(20, 0.3, 0.3, 30, 0.8)**; no cutoff change was warranted.
Practice mean: **0.776009**. Forecast log-MAE: **0.696059**.
Grouped leave-one-week-out mean: **0.759396**, 12/12 passes; p06 selects a different
parameter tuple and scores 0.417203, other held-out rows match the main scores.
This is a public-data diagnostic, not an unbiased hidden-test prediction.

Cutoff sensitivity with other parameters fixed:

| Cutoff | Passes | Mean score | Empty weeks with false picks |
|---|---:|---:|---:|
| 0.50 | 9/12 | 0.555779 | 2 |
| 0.65 | 11/12 | 0.667360 | 1 |
| 0.80 | 12/12 | 0.776009 | 0 |
| 1.00 | 12/12 | 0.755677 | 0 |
| 1.20 | 10/12 | 0.681589 | 0 |
| 1.50 | 7/12 | 0.555260 | 0 |
| 1.80 | 7/12 | 0.555260 | 0 |

## Per-case dev results

Every row also passed its independent house-checker invocation. Scores are the
checker's ranking metric; points are the official bar-based dev awards. Times
include interpreter startup, parsing and file output, maximum of three processes.

| Case | Week | Breakouts | Picks | Score | Points | Max ms |
|---|---|---:|---:|---:|---:|---:|
| ex1 | example | 1 | 1 | 1.0000 | 4/4 | 46.40 |
| p01 | quiet | 2 | 2 | 0.6131 | 8/8 | 106.00 |
| p02 | quiet | 2 | 2 | 0.6131 | 8/8 | 55.83 |
| p03 | quiet | 3 | 2 | 0.7654 | 8/8 | 57.05 |
| p04 | normal | 5 | 5 | 0.6548 | 8/8 | 52.91 |
| p05 | normal | 4 | 2 | 0.6367 | 8/8 | 49.97 |
| p06 | normal | 7 | 6 | 0.6166 | 8/8 | 58.67 |
| p07 | viral | 15 | 10 | 0.7191 | 8/8 | 49.88 |
| p08 | viral | 14 | 10 | 0.8669 | 8/8 | 52.45 |
| p09 | viral | 16 | 10 | 0.8263 | 8/8 | 58.41 |
| p10 | none | 0 | 0 | 1.0000 | 8/8 | 57.32 |
| p11 | none | 0 | 0 | 1.0000 | 8/8 | 129.72 |
| p12 | none | 0 | 0 | 1.0000 | 8/8 | 55.83 |

ex1 returns only g114. The three no-breakout weeks emit empty lists and score 1.
39 public cold runs: min **44.14 ms**, median **51.75 ms**, max **129.72 ms**,
against the **2000 ms** cap. All three runs of every input produced identical
bytes. A 340-strong-candidate stress case returned ten valid unique ids;
maximum of its three processes: **76.63 ms**.

## Synthetic and edge validation

| Hand-authored fixture | Observed ids | Result |
|---|---|---|
| quiet | g1 | PASS |
| viral_spike | g1, g2 | PASS: sustained grower precedes spike |
| steady_growth | g2, g1 | PASS |
| no_breakout | empty | PASS |
| all_flat | empty | PASS |
| ex1_shape | g1 | PASS: seven days and no creator |

Nine unittest methods pass, covering these six behaviors; empty games;
all-ineligible games; 24,999 versus 25,000 and a trillion visits; zero counts;
one/two-day evidence; favorites=visits; duplicated records; more than ten
strong candidates; deterministic lexical ties; closed-stdin file transport;
stdin fallback; fixture consistency and hand-computed scoring examples.
Tests first failed without the runtime and calibration metric, then passed.
A final fixture-consistency test caught totals smaller than their fourteen-day
histories; the literal totals were corrected to 11,600 and 15,059 and all tests
were rerun. This did not change the runtime or public-case predictions.
The small viral fixture deliberately checks the brief's permitted weaker-spike
ordering, rather than demanding exclusion under its unusually strong median drift.

## Reproduction, provenance and local limits

Run `python3.13 -m unittest discover -s tests -v`, `python3.13 tests/calibrate.py`
and `python3.13 tests/validate.py` from this repository. The latter two scripts
write only `/tmp/radar-rebuild-calibration.json` and
`/tmp/radar-rebuild-validation.json`. Calibration took 1.641 seconds in this run.
From the adjacent kit, the official command is:

```sh
TMPDIR=/tmp node cli/makefun.mjs grade-local --kit . --bot ../repo --driver process
```

No --save was used. Its log is `/tmp/radar-rebuild-grade.log`; final-HEAD regrade
uses `/tmp/radar-rebuild-grade-final.log`. The CLI verified all 52 kit files and
the public dataset before grading. First successful rebuilt commit was
`d77e66385d6bd9fd551e30627c550487e2d46c50`; final HEAD is reported in the handoff.
Default sandbox Git writes and grader git-init were blocked; approved local
execution resolved those restrictions without any remote operation.

Host Python is 3.13.18 and Node is 24.22.1. The process driver is unisolated;
server Python/image and grader Node differ. Local hashes and resource isolation
therefore are not equivalent to the server. No transcript bundle was supplied
and no recording or submission gate was run. The CLI's no_transcripts,
cost_unpriced and prize-ineligibility notes concern this local invocation;
this report does not claim the witnessed/authorship gates have been verified.
Hidden games with no visible pre-breakout signal cannot be reliably predicted.
Public-data success does not establish hidden-test performance.

All seventeen final tracked files were freshly authored in this session:
.gitignore, .makefun/owner.json, BUILD-REPORT.md, LICENSE, README.md, main.py;
tests/PLAN.md, tests/calibrate.py, tests/validate.py, tests/test_metrics.py,
tests/test_ranker.py; and six tests/synthetic/*.in fixtures. Old calibration/
validation JSON, old code, and the rebuild brief were removed with git rm.
The final tree contains source, prose and hand-authored fixtures only. Generated
logs, answers and measurement JSON stay outside the committed tree in /tmp.
