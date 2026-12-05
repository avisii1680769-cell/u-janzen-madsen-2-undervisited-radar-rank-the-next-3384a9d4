"""Fit only on public practice snapshots; put machine evidence in /tmp."""
import itertools
import json
import math
from pathlib import Path
from statistics import mean
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import main as model

KIT = ROOT.parent / 'u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit'


def ranking_score(picks, truth):
    if not truth:
        return float(not picks)
    length = max(len(picks), min(10, len(truth)))
    denominator = sum(1 / math.log2(rank + 2) for rank in range(length))
    return sum(1 / math.log2(rank + 2) for rank, identity in enumerate(picks)
               if identity in truth) / denominator


def practice_cases(kit):
    cases = []
    for path in sorted((kit / 'examples/input').glob('p*.in')):
        snapshot = json.loads(path.read_text())
        reference = json.loads((kit / 'examples/reference' / (path.stem + '.out')).read_text())
        candidates = []
        for game in snapshot['games']:
            if game['visits'] >= 25000:
                continue
            parts = model.features(game)
            if parts is not None:
                actual = max(0, reference['outcomes'][game['id']] - game['visits'])
                candidates.append((game['id'], game['visits'], parts, actual))
        cases.append({'id': path.stem, 'truth': reference['breakouts'],
                      'drift': model.platform_drift(snapshot['games']),
                      'candidates': candidates})
    if len(cases) != 12:
        raise ValueError('Expected exactly twelve public practice cases')
    return cases


def selection_key(row, cases, indices):
    scores = [row['scores'][index] for index in indices]
    empty_correct = sum(row['picks'][index] == [] for index in indices
                        if not cases[index]['truth'])
    return (empty_correct, sum(value >= 0.4 for value in scores),
            min(scores), mean(scores), -mean(row['errors'][index] for index in indices))


def calibrate(kit):
    started = time.perf_counter()
    cases = practice_cases(kit)
    grid = []
    for tau, favorite, session in itertools.product([8, 12, 16, 20], [0, 0.3, 0.6], [0, 0.3, 0.6]):
        base = [[(identity, visits, model.forecast(parts, tau, favorite, session), actual)
                 for identity, visits, parts, actual in case['candidates']] for case in cases]
        for drift in [0, 15, 30]:
            ordered = []
            errors = []
            for case, predictions in zip(cases, base):
                multiplier = math.exp(drift * case['drift'])
                ordered.append(sorted(((future * multiplier / (100000 - visits), identity)
                                       for identity, visits, future, _ in predictions),
                                      key=lambda pair: (-pair[0], pair[1])))
                errors.append(mean(abs(math.log1p(future * multiplier) - math.log1p(actual))
                                   for _, _, future, actual in predictions))
            for cutoff in [0.5, 0.65, 0.8, 1.0, 1.2, 1.5, 1.8]:
                picks = [[identity for value, identity in row if value >= cutoff][:10] for row in ordered]
                scores = [ranking_score(chosen, case['truth']) for chosen, case in zip(picks, cases)]
                grid.append({'parameters': [tau, favorite, session, drift, cutoff],
                             'scores': scores, 'picks': picks, 'errors': errors})
    indices = list(range(len(cases)))
    best = max(grid, key=lambda row: selection_key(row, cases, indices))
    heldout = []
    for index, case in enumerate(cases):
        selected = max(grid, key=lambda row: selection_key(row, cases, [i for i in indices if i != index]))
        heldout.append({'case': case['id'], 'parameters': selected['parameters'],
                        'score': selected['scores'][index]})
    sensitivity = [{'cutoff': row['parameters'][4], 'passes': sum(s >= 0.4 for s in row['scores']),
                    'mean': mean(row['scores']),
                    'false_active_weeks': sum(bool(row['picks'][i]) for i in indices if not cases[i]['truth'])}
                   for row in grid if row['parameters'][:4] == list(model.DEFAULTS[:4])]
    report = {'grid_size': len(grid), 'selected_parameters': best['parameters'],
              'selection_order': ['empty_weeks', 'passes', 'minimum_score', 'mean_score', 'negative_log_mae'],
              'mean_score': mean(best['scores']), 'log_mae': mean(best['errors']),
              'per_case': [{'case': case['id'], 'score': best['scores'][i],
                            'picks': best['picks'][i]} for i, case in enumerate(cases)],
              'heldout': heldout, 'heldout_mean': mean(row['score'] for row in heldout),
              'cutoff_sensitivity': sensitivity, 'elapsed_seconds': time.perf_counter() - started}
    destination = Path('/tmp/radar-rebuild-calibration.json')
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print('Grid:', len(grid), 'Selected:', best['parameters'])
    for row in report['per_case']:
        print(f"{row['case']}: {row['score']:.6f}, picks={len(row['picks'])}")
    print('Mean:', report['mean_score'], 'Held-out mean:', report['heldout_mean'])
    print('Cutoff sensitivity:', json.dumps(sensitivity))
    print(f'Elapsed: {report["elapsed_seconds"]:.3f}s; evidence: {destination}')
    return report


if __name__ == '__main__':
    calibrate(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else KIT)
