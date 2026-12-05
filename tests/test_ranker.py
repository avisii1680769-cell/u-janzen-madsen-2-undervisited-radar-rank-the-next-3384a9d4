"""Behavioral checks: abstention, robust growth, eligibility and transport."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def invoke(snapshot):
    env = dict(os.environ, MAKEFUN_INPUT_DIR='/nonexistent-radar-input')
    result = subprocess.run([sys.executable, str(ROOT / 'main.py')],
                            input=json.dumps(snapshot), text=True,
                            capture_output=True, env=env, timeout=2)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)['ranked']


class RankerTests(unittest.TestCase):
    def strong(self, identity='g1'):
        return {'id': identity, 'visits': 14000, 'favorites': 1260,
                'avg_session_min': 28, 'days_since_release': 14,
                'daily_visits': [80, 108, 146, 197, 266, 359, 485,
                                 655, 884, 1193, 1611, 2175, 2936, 3964]}

    def test_synthetic_scenarios(self):
        expectations = {'quiet': ['g1'], 'viral_spike': ['g1'],
                        'steady_growth': ['g2', 'g1'], 'no_breakout': [],
                        'all_flat': [], 'ex1_shape': ['g1']}
        for name, expected in expectations.items():
            with self.subTest(name=name):
                snapshot = json.loads((ROOT / 'tests/synthetic' / (name + '.in')).read_text())
                result = invoke(snapshot)
                if name == 'viral_spike':
                    self.assertIn('g1', result)
                    if 'g2' in result:
                        self.assertLess(result.index('g1'), result.index('g2'))
                else:
                    self.assertEqual(result, expected)

    def test_synthetic_input_consistency(self):
        for path in sorted((ROOT / 'tests/synthetic').glob('*.in')):
            with self.subTest(fixture=path.name):
                snapshot = json.loads(path.read_text())
                identities = []
                for game in snapshot['games']:
                    counts = game['daily_visits']
                    self.assertIn(len(counts), [7, 14])
                    self.assertTrue(all(isinstance(value, int) and value >= 0 for value in counts))
                    self.assertGreaterEqual(game['visits'], sum(counts))
                    self.assertLessEqual(game['favorites'], game['visits'])
                    age = game['days_since_release']
                    if age <= len(counts):
                        self.assertEqual(game['visits'], sum(counts))
                        self.assertTrue(all(value == 0 for value in counts[:len(counts)-age]))
                    identities.append(game['id'])
                self.assertEqual(len(identities), len(set(identities)))

    def test_eligibility_boundary(self):
        below = self.strong('below')
        below['visits'] = 24999
        at = self.strong('at')
        at['visits'] = 25000
        above = self.strong('above')
        above['visits'] = 10**12
        self.assertEqual(invoke({'games': [below, at, above]}), ['below'])
        self.assertEqual(invoke({'games': [at, above]}), [])

    def test_insufficient_evidence(self):
        zero = self.strong('zero')
        zero['daily_visits'] = [0] * 14
        launch = self.strong('new')
        launch.update(days_since_release=1, daily_visits=[0] * 13 + [14000])
        self.assertEqual(invoke({'games': [zero, launch]}), [])
        self.assertEqual(invoke({'games': []}), [])

    def test_unique_ids_limit_and_tie_break(self):
        games = [self.strong(f'g{i:02}') for i in range(15)]
        self.assertEqual(invoke({'games': games + games}),
                         ['g00', 'g01', 'g02', 'g03', 'g04',
                          'g05', 'g06', 'g07', 'g08', 'g09'])
        self.assertEqual(invoke({'games': list(reversed(games))}),
                         invoke({'games': games}))

    def test_extreme_quality_and_release_padding(self):
        game = self.strong()
        game['favorites'] = game['visits']
        self.assertEqual(invoke({'games': [game]}), ['g1'])
        game.update(days_since_release=2, daily_visits=[0]*12 + [3000, 11000])
        self.assertEqual(invoke({'games': [game]}), [])

    def test_file_mode_and_determinism(self):
        snapshot = {'games': [self.strong()]}
        with tempfile.TemporaryDirectory(prefix='radar-test-', dir='/tmp') as folder:
            base = Path(folder)
            (base / 'input').mkdir()
            (base / 'output').mkdir()
            (base / 'input/case.in').write_text(json.dumps(snapshot))
            env = dict(os.environ, MAKEFUN_INPUT_DIR=str(base / 'input'),
                       MAKEFUN_OUTPUT_DIR=str(base / 'output'))
            results = []
            for _ in range(2):
                run = subprocess.run([sys.executable, str(ROOT / 'main.py')],
                                     stdin=subprocess.DEVNULL, capture_output=True,
                                     env=env, timeout=2)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertEqual(run.stdout, b'')
                results.append((base / 'output/case.out').read_bytes())
            self.assertEqual(results[0], results[1])
            self.assertEqual(json.loads(results[0]), {'ranked': ['g1']})
            self.assertEqual(invoke(snapshot), ['g1'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
