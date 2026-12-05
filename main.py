"""Rank undervisited games using robust, decaying growth forecasts."""
import json
import math
import os
from pathlib import Path
from statistics import median
import sys

DEFAULTS = (20, 0.3, 0.3, 30, 0.8)


def active_history(game):
    counts = game.get('daily_visits', [])
    age = max(0, int(game.get('days_since_release', len(counts))))
    return [max(0, float(value)) for value in counts[-age:]] if age else []


def platform_drift(games):
    changes = []
    for game in games:
        counts = game.get('daily_visits', [])
        if len(counts) < 7 or game.get('days_since_release', 0) < len(counts):
            continue
        first = sum(counts[:4]) / 4
        last = sum(counts[-4:]) / 4
        changes.append(math.log((last + 1) / (first + 1)) / (len(counts) - 4))
    return median(changes) if changes else 0.0


def features(game):
    counts = active_history(game)
    positive = sum(value > 0 for value in counts)
    if positive < 3:
        return None
    logs = [math.log1p(value) for value in counts]
    slopes = [(logs[right] - logs[left]) / (right - left)
              for left in range(len(logs))
              for right in range(left + 2, len(logs))]
    growth = max(-0.2, min(0.35, median(slopes)))
    intercept = median(value - growth * index for index, value in enumerate(logs))
    fitted = max(0.0, math.expm1(intercept + growth * (len(counts) - 1)))
    level = min(sum(counts[-3:]) / min(3, len(counts)), 1.5 * fitted)
    if any((after + 1) > 3 * (before + 1)
           for before, after in zip(counts, counts[1:])):
        growth = min(growth, 0.02)
        level *= 0.5
    if growth > 0:
        growth *= min(1.0, (len(counts) - 1) / 7)
    visits = game.get('visits', 0)
    ratio = max(0.005, min(0.15, game.get('favorites', 0) / max(1, visits)))
    session = max(2.0, min(45.0, game.get('avg_session_min', 0)))
    return level, growth, ratio, session, min(1.0, positive / 5)


def forecast(parts, tau, favorite_power, session_power):
    level, growth, ratio, session, evidence = parts
    horizon = sum(math.exp(growth * tau * (1 - math.exp(-day / tau)))
                  for day in range(1, 31))
    quality = (ratio / 0.06)**favorite_power * (session / 15)**session_power
    return level * horizon * quality * evidence


def ranked(snapshot, parameters=DEFAULTS):
    tau, favorite_power, session_power, drift_power, cutoff = parameters
    games = snapshot.get('games', [])
    drift = platform_drift(games)
    multiplier = math.exp(max(-100, min(100, drift_power * drift)))
    scores = {}
    ineligible = {game.get('id') for game in games if game.get('visits', 0) >= 25000}
    for game in games:
        identity = game.get('id')
        if not isinstance(identity, str) or identity in ineligible:
            continue
        parts = features(game)
        if parts is None:
            continue
        score = (forecast(parts, tau, favorite_power, session_power) * multiplier
                 / (100000 - game.get('visits', 0)))
        if score >= cutoff:
            scores[identity] = max(score, scores.get(identity, 0))
    return sorted(scores, key=lambda identity: (-scores[identity], identity))[:10]


def main():
    source = Path(os.environ.get('MAKEFUN_INPUT_DIR', '/input'))
    files = sorted(source.glob('*.in')) if source.is_dir() else []
    if files:
        path = files[0]
        snapshot = json.loads(path.read_text(encoding='utf-8-sig'))
        destination = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
        destination.mkdir(parents=True, exist_ok=True)
        answer = destination / (path.stem + '.out')
        answer.write_text(json.dumps({'ranked': ranked(snapshot)}, separators=(',', ':')) + '\n',
                          encoding='utf-8')
    else:
        snapshot = json.load(sys.stdin)
        print(json.dumps({'ranked': ranked(snapshot)}, separators=(',', ':')))


if __name__ == '__main__':
    main()
