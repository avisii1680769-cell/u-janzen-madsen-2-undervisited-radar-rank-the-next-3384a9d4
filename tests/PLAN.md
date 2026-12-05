# Witnessed rebuild plan and execution ledger

Goal: rebuild the prose ranker afresh in this repository, without reading old code.
Architecture: stdlib Python runtime, subprocess behavior tests, read-only public
kit inputs/outcomes for calibration and independent house-checker validation.
Constraints: deterministic; under 2 seconds; ten unique eligible ids at most;
all final files authored in this session; generated evidence solely in /tmp.

1. Write six literal synthetic snapshots and boundary/transport tests; verify
   they fail without main.py. Implement active-history trimming, robust slope,
   decaying forecasts, quality, drift, cutoff and file/stdin protocol. Run suite.
2. Write fresh grid calibration and validation scripts. Print per-case scores,
   perform grouped held-out checks, invoke each official house checker and
   measure three cold processes per case. Keep all machine outputs in /tmp.
3. Commit runtime and tools logically. Run grade-local from kit without --save.
   Write fresh README, MIT license and report using this session's results.
   Audit final paths, delete rebuild brief/generated files, commit and regrade.

Review focus: seven-day and release-padded history; insufficient positive days;
25,000 eligibility boundary; duplicate records and cap; deterministic file mode
with closed stdin. All have observable behavior tests.

Ruling: user explicitly authorizes native execution here; preserve this repo
location and history, without worktree, publication, payment or remote changes.
Ruling: existing .git is read-only in default sandbox; approved local Git calls
are required. First attempted cleanup failed; subsequent explicit git rm removed
old runtime/tooling and the rebuild brief. No old code was opened.
Test-first evidence: after deleting main.py, all six methods failed (eleven
assertions/subtests), because the entrypoint was absent. Initial test execution
before cleanup inadvertently ran the old entrypoint and is not rebuild evidence.

Task 1 complete: six runtime unittest methods green. The viral fixture's tiny
platform sample has positive median drift, so its spike is second rather than
excluded. The brief explicitly permits ranking below sustained growers; the test
now asserts that contract instead of a stricter empty-spike requirement.
Task 2 calibration complete: 756 tuples, selected (20, .3, .3, 30, .8);
12/12 practice passes. Two metric tests first failed for absent calibration code,
then the complete eight-method unittest suite passed. Machine evidence: /tmp.
Task 2 validation complete: every house checker passed; three cold processes per
public case produced identical bytes. Cold maximum 80.96 ms; 340-candidate
stress maximum 55.38 ms, valid ten-id output. No generated file was put in Git.
Task 3 audit: official grade at rebuilt source commit was 100/100, 13/13,
L1 byte-identical. Fixture consistency exposed three totals below the sum of
observed counts; literal totals corrected, then all nine test methods and all
thirteen house checks passed. Latest public cold maximum: 129.72 ms; stress:
76.63 ms. Removed ignored legacy tests/calibration.log without reading it.
Final file audit found exactly the seventeen newly authored paths listed in
BUILD-REPORT.md. No generated file is included. Final report/fixture commit is
followed by a local regrade of final HEAD; no remote/submission/payment actions.
