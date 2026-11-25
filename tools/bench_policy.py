"""Compare curated policy against baseline / example policies on the same team."""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIM = ROOT / 'simulator'
sys.path.insert(0, str(SIM))
os.chdir(SIM)  # engine.load_all() resolves cynthia_data relative to cwd

from engine.policy import load_policy_from_source  # noqa: E402
from engine.runner import evaluate  # noqa: E402
from engine.baseline_policy import choose_move as baseline  # noqa: E402

VARIANTS = ['public_canonical', 'policy', 'offensive', 'defensive', 'speed', 'status']
SEEDS = range(int(os.environ.get('N_SEEDS', '50')))

candidates = {
    'baseline': baseline,
    'curated': load_policy_from_source((ROOT / 'policy.py').read_text(), sandbox=False),
    'policy1': load_policy_from_source((ROOT / 'policy1.py').read_text(), sandbox=False),
    'official_best': load_policy_from_source((SIM / 'examples/best_policy.py').read_text(), sandbox=False),
}
team = str(ROOT / 'old_teams/team1.json')

print(f"{'policy':16}" + ''.join(f'{v:>16}' for v in VARIANTS) + f"{'mean':>8}")
for name, pol in candidates.items():
    row = [evaluate(team, seeds=SEEDS, variant=v, policy=pol)['win_rate'] for v in VARIANTS]
    print(f"{name:16}" + ''.join(f'{x:15.0f}%' for x in row) + f'{sum(row)/len(row):7.1f}%', flush=True)
