#!/usr/bin/env bash
# File a battle log from the actual simulator into logs/ with the expected name.
#
# Usage:
#   ./save_log.sh <logfile> [seed] [policy_num] [team_num]
#
#   seed        defaults to the "Seed:" line in the log
#   policy_num  defaults to 2  (policy2.py)
#   team_num    defaults to 2  (team2.json)
#
# Examples:
#   ./save_log.sh ~/Downloads/log.txt
#   ./save_log.sh ~/Downloads/log.txt 792963
#   ./save_log.sh ~/Downloads/log.txt 792963 2 2

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <logfile> [seed] [policy_num] [team_num]" >&2
    exit 1
fi

src="$1"
if [[ ! -f "$src" ]]; then
    echo "Error: log file not found: $src" >&2
    exit 1
fi

seed="${2:-}"
if [[ -z "$seed" ]]; then
    seed="$(grep -m1 -Eo 'Seed:[[:space:]]*[0-9]+' "$src" | grep -Eo '[0-9]+' || true)"
fi
if [[ -z "$seed" ]]; then
    echo "Error: no seed given and none found in the log. Pass it as the second argument." >&2
    exit 1
fi

policy_num="${3:-2}"
team_num="${4:-2}"

mkdir -p "$LOG_DIR"
dest="$LOG_DIR/log${seed}_${policy_num}_${team_num}.txt"
cp "$src" "$dest"
echo "Saved: $dest"
