#!/usr/bin/env bash
# File a battle log from the actual simulator into logs/ with the expected name.
# The seed is always read from the log's "Seed:" line; it is never passed by hand.
#
# Usage:
#   ./save_log.sh <logfile> [policy_num] [team_num]
#
#   policy_num  defaults to 11 (versions/policies/policy11.py / policy.py)
#   team_num    defaults to 5  (versions/teams/team5.json / team.json)
#
# Examples:
#   ./save_log.sh ~/Downloads/log.txt
#   ./save_log.sh ~/Downloads/log.txt 3 3

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"

if [[ $# -lt 1 || $# -gt 3 ]]; then
    echo "Usage: $0 <logfile> [policy_num] [team_num]" >&2
    exit 1
fi

src="$1"
if [[ ! -f "$src" ]]; then
    echo "Error: log file not found: $src" >&2
    exit 1
fi

seed="$(grep -m1 -Eio 'seed[[:space:]]*[:=][[:space:]]*[0-9]+' "$src" | grep -Eo '[0-9]+' | tail -n1 || true)"
if [[ -z "$seed" ]]; then
    echo "Error: no Seed line found in $src" >&2
    exit 1
fi

policy_num="${2:-11}"
team_num="${3:-5}"
if [[ ! "$policy_num" =~ ^[0-9]+$ || ! "$team_num" =~ ^[0-9]+$ ]]; then
    echo "Error: policy_num and team_num must be integers" >&2
    exit 1
fi

mkdir -p "$LOG_DIR"
dest="$LOG_DIR/log${seed}_${policy_num}_${team_num}.txt"
cp "$src" "$dest"
echo "Saved: $dest"
