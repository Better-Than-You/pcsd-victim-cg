"""Sweep curated-policy switching thresholds (experiment harness, not a submission artifact)."""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIM = ROOT / 'simulator'
sys.path.insert(0, str(SIM))
os.chdir(SIM)  # engine.load_all() resolves cynthia_data relative to cwd

from engine.policy import load_policy_from_source  # noqa: E402
from engine.runner import evaluate  # noqa: E402

VARIANTS = ['public_canonical', 'policy', 'offensive', 'defensive', 'speed', 'status']
SEEDS = range(int(os.environ.get('N_SEEDS', '50')))
base_src = (ROOT / 'policy.py').read_text()

patches = {
    'base': [],
    'margin15': [('best_sw_score > stay_score + 35.0', 'best_sw_score > stay_score + 15.0')],
    'margin55': [('best_sw_score > stay_score + 35.0', 'best_sw_score > stay_score + 55.0')],
    'cd1': [('turn - _last_switch_turn >= 2', 'turn - _last_switch_turn >= 1')],
    'cd3': [('turn - _last_switch_turn >= 2', 'turn - _last_switch_turn >= 3')],
    'walled020': [('best_frac < 0.14', 'best_frac < 0.20')],
    'danger045': [('best_frac < 0.32', 'best_frac < 0.45')],
    'aggressive': [
        ('best_sw_score > stay_score + 35.0', 'best_sw_score > stay_score + 15.0'),
        ('best_frac < 0.32', 'best_frac < 0.45'),
    ],
    'conservative': [
        ('best_sw_score > stay_score + 35.0', 'best_sw_score > stay_score + 55.0'),
        ('turn - _last_switch_turn >= 2', 'turn - _last_switch_turn >= 3'),
    ],
}

team = str(ROOT / 'teams/team_current.json')
print(f"{'policy':16}" + ''.join(f'{v:>16}' for v in VARIANTS) + f"{'mean':>8}")
results = {}
for name, edits in patches.items():
    src = base_src
    for old, new in edits:
        assert old in src, (name, old)
        src = src.replace(old, new)
    pol = load_policy_from_source(src, sandbox=False)
    row = [evaluate(team, seeds=SEEDS, variant=v, policy=pol)['win_rate'] for v in VARIANTS]
    results[name] = row
    print(f"{name:16}" + ''.join(f'{x:15.0f}%' for x in row) + f'{sum(row)/len(row):7.1f}%', flush=True)

print('\nRanking:')
for name, row in sorted(results.items(), key=lambda kv: -sum(kv[1])):
    print(f'  {name:16} {sum(row)/len(row):5.1f}%  {row}')
