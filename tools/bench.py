"""Benchmark every team in teams/ across the six public variants of the local simulator."""
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIM = ROOT / 'simulator'
sys.path.insert(0, str(SIM))
os.chdir(SIM)  # engine.load_all() resolves cynthia_data relative to cwd

from engine.policy import load_policy_from_source, check_policy_file  # noqa: E402
from engine.runner import evaluate  # noqa: E402

POLICY_PATH = ROOT / 'policy.py'
chk = check_policy_file(str(POLICY_PATH))
if not chk['valid']:
    raise SystemExit(f'policy invalid: {chk}')
policy = load_policy_from_source(POLICY_PATH.read_text(), sandbox=False)

VARIANTS = ['public_canonical', 'policy', 'offensive', 'defensive', 'speed', 'status']
SEEDS = range(int(os.environ.get('N_SEEDS', '100')))
team_files = sorted((ROOT / 'teams').glob('team_*.json'))
if len(sys.argv) > 1:
    wanted = set(sys.argv[1:])
    team_files = [p for p in team_files if p.stem in wanted]

print(f"{'team':22}" + ''.join(f'{v:>16}' for v in VARIANTS) + f"{'mean':>8}")
summary = {}
for tf in team_files:
    row = [evaluate(str(tf), seeds=SEEDS, variant=v, policy=policy)['win_rate'] for v in VARIANTS]
    mean = sum(row) / len(row)
    summary[tf.stem] = (row, mean)
    print(f"{tf.stem:22}" + ''.join(f'{x:15.0f}%' for x in row) + f'{mean:7.1f}%', flush=True)

print('\nRanking by mean win rate over 6 public variants:')
for name, (row, mean) in sorted(summary.items(), key=lambda kv: -kv[1][1]):
    print(f'  {name:22} {mean:5.1f}%  {row}')
