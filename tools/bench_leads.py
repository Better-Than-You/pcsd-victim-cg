"""Test which team member should occupy slot 0 (the player lead)."""
import json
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
policy = load_policy_from_source((ROOT / 'policy.py').read_text(), sandbox=False)
base = json.loads((ROOT / 'teams/team_current.json').read_text())['pokemon']

print(f"{'lead':16}" + ''.join(f'{v:>16}' for v in VARIANTS) + f"{'mean':>8}")
rows = {}
for i, lead in enumerate(base):
    team = [lead] + [m for j, m in enumerate(base) if j != i]
    row = [evaluate(team, seeds=SEEDS, variant=v, policy=policy)['win_rate'] for v in VARIANTS]
    rows[lead['species']] = row
    print(f"{lead['species']:16}" + ''.join(f'{x:15.0f}%' for x in row) + f'{sum(row)/len(row):7.1f}%', flush=True)

print('\nRanking:')
for name, row in sorted(rows.items(), key=lambda kv: -sum(kv[1])):
    print(f'  {name:16} {sum(row)/len(row):5.1f}%  {row}')
