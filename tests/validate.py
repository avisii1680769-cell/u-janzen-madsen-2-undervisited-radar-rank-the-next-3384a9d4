"""Cold-run every public case and check it using the independent house checker."""
import json
import os
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from calibrate import KIT, ranking_score


def cold_runs(snapshot_bytes, case_id, base):
    source = base / 'input'
    target = base / 'output'
    source.mkdir()
    target.mkdir()
    (source / (case_id + '.in')).write_bytes(snapshot_bytes)
    environment = dict(os.environ, MAKEFUN_INPUT_DIR=str(source),
                       MAKEFUN_OUTPUT_DIR=str(target), PYTHONDONTWRITEBYTECODE='1')
    elapsed = []
    outputs = []
    for _ in range(3):
        answer = target / (case_id + '.out')
        answer.unlink(missing_ok=True)
        started = time.perf_counter()
        process = subprocess.run([sys.executable, str(ROOT / 'main.py')],
                                 stdin=subprocess.DEVNULL, capture_output=True,
                                 env=environment, timeout=2)
        elapsed.append((time.perf_counter() - started) * 1000)
        if process.returncode != 0 or process.stdout:
            raise AssertionError(f'{case_id}: process transport failed: {process.stderr!r}')
        outputs.append(answer.read_bytes())
    if len(set(outputs)) != 1:
        raise AssertionError(f'{case_id}: nondeterministic bytes')
    picks = json.loads(outputs[0])['ranked']
    games = json.loads(snapshot_bytes)['games']
    eligible = {game['id'] for game in games if game['visits'] < 25000}
    assert len(picks) <= 10 and len(picks) == len(set(picks))
    assert all(isinstance(identity, str) and identity in eligible for identity in picks)
    return {'picks': picks, 'milliseconds': elapsed, 'deterministic': True}, answer


def validate(kit):
    started = time.perf_counter()
    rows = []
    with tempfile.TemporaryDirectory(prefix='radar-validation-', dir='/tmp') as directory:
        base = Path(directory)
        for path in sorted((kit / 'examples/input').glob('*.in')):
            folder = base / path.stem
            folder.mkdir()
            row, answer = cold_runs(path.read_bytes(), path.stem, folder)
            reference_path = kit / 'examples/reference' / (path.stem + '.out')
            reference = json.loads(reference_path.read_text())
            truth = reference.get('breakouts', reference['ranked'])
            checker = subprocess.run(['node', str(kit / 'examples/reference/checker/pack/main.ts'),
                                      str(path), str(reference_path), str(answer)],
                                     capture_output=True, text=True, timeout=2.5)
            assert checker.returncode == 0, f'{path.stem}: {checker.stdout} {checker.stderr}'
            row.update(case=path.stem, score=ranking_score(row['picks'], truth),
                       checker=checker.stdout.strip(), breakouts=len(truth))
            printed = re.search(r'score ([0-9.]+)', checker.stdout)
            assert printed and abs(float(printed[1]) - row['score']) < 0.000051
            rows.append(row)
            print(f"{path.stem}: {row['checker']}; picks={len(row['picks'])}; max={max(row['milliseconds']):.2f}ms")
        stress = {'games': [{'id': f'g{i:03}', 'visits': 14000, 'favorites': 1260,
                             'avg_session_min': 28, 'days_since_release': 14,
                             'daily_visits': [80,108,146,197,266,359,485,655,884,1193,1611,2175,2936,3964]}
                            for i in range(340)]}
        folder = base / 'stress'
        folder.mkdir()
        stress_row, _ = cold_runs(json.dumps(stress).encode(), 'stress', folder)
        assert len(stress_row['picks']) == 10
    assert len(rows) == 13
    timings = [value for row in rows for value in row['milliseconds']]
    report = {'cases': rows, 'stress': stress_row, 'cold_runs': len(timings),
              'timing_ms': {'min': min(timings), 'median': median(timings), 'max': max(timings)},
              'elapsed_seconds': time.perf_counter() - started}
    destination = Path('/tmp/radar-rebuild-validation.json')
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print('All 13 house checks pass; all 39 outputs deterministic.')
    print('Cold timing ms:', report['timing_ms'])
    print(f"Stress max={max(stress_row['milliseconds']):.2f}ms; {len(stress_row['picks'])} picks")
    print(f'Evidence: {destination}')
    return report


if __name__ == '__main__':
    validate(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else KIT)
