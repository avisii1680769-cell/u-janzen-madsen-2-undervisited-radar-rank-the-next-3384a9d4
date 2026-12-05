# Undervisited Radar
[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/avisii1680769-cell/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/avisii1680769-cell/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/competitions/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Python 3.13, standard library only. Forecast which games below 25,000 visits
will reach 100,000 total visits during the next thirty days. Return up to ten
unique ids, ordered by a deterministic confidence score; abstain when weak.

The runtime trims pre-release padding, estimates median pairwise log growth,
limits isolated spikes and short-history extrapolation, then projects growth
that decays with a twenty-day time constant. Favorites and session length
adjust quality. Median platform drift includes established ineligible games.
The selection cutoff is 0.8. Names, creators and dates do not influence scores;
no practice answers, game-specific constants or runtime network calls are used.

## Running

Run `python3.13 main.py`. It discovers `/input/*.in` and writes the matching
`/output/<id>.out` as compact JSON with a `ranked` list. The process driver's
`MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` variables override those directories.
With no input file, it reads stdin and writes stdout for manual testing.

## Reproducing local checks

From this repository:

```sh
python3.13 -m unittest discover -s tests -v
python3.13 tests/calibrate.py
python3.13 tests/validate.py
```

The last two commands locate the adjacent competition kit automatically, or
accept its path as an argument. Calibration searches 756 parameter tuples,
reports each practice score and repeats selection with each week held out.
Validation runs three fresh file-mode processes per public case, compares bytes,
calls the house checker per case and exercises 340 strong candidates.
All generated evidence goes to `/tmp/radar-rebuild-*.json`, never this repo.
The six committed synthetic input files are hand-authored fixtures.

For the official local dev grade, run from the adjacent kit directory:

```sh
TMPDIR=/tmp node cli/makefun.mjs grade-local --kit . --bot ../repo --driver process
```

No `--save` is used. This is local testing, with no publication or payment.
The process driver uses host runtimes and does not reproduce server isolation.
See `BUILD-REPORT.md` for this rebuild's measured results and limits. MIT licensed.
