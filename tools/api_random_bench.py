#!/usr/bin/env python3
"""Benchmark teams through the local UI's POST /api/evaluate endpoint.

The endpoint accepts an explicit seed list; it does not randomize by itself.
This script generates one reproducible randomized seed list per variant and
uses that same list for every arm so comparisons stay paired.

It starts a separate launch_ui.py server per variant with Cynthia pinned to a
public-derived what-if roster. It never reads variants_private/.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "CynthiaXCustodia"
LOGS = ROOT / "logs"
TMP = Path("/tmp/opencode/gauntlet_api_bench")


def load_team(path: Path) -> list:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        for key in ("pokemon", "team"):
            if isinstance(raw.get(key), list):
                raw = raw[key]
                break
        else:
            raise ValueError(f"{path}: no 'pokemon' or 'team' list")
    if not isinstance(raw, list) or len(raw) != 6:
        raise ValueError(f"{path}: expected 6 Pokemon")
    return raw


def make_seeds(count: int, base: int, variant: str) -> list[int]:
    rng = random.Random(f"{base}:{variant}")
    return sorted(rng.sample(range(1, 900001), count))


def wait_for_server(port: int, proc: subprocess.Popen, timeout: float = 90.0) -> None:
    deadline = time.time() + timeout
    url = f"http://127.0.0.1:{port}/"
    last = ""
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"server exited early: {proc.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                if resp.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = str(exc)
        time.sleep(0.5)
    raise TimeoutError(f"server did not start: {last}")


def post_evaluate(port: int, payload: dict[str, Any], timeout: float = 1800.0) -> dict[str, Any]:
    url = f"http://127.0.0.1:{port}/api/evaluate"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8")
    data = json.loads(body)
    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError(f"API error: {data}")
    return data


def start_server(variant: str, port: int) -> subprocess.Popen:
    log_path = TMP / f"server_{variant}_{port}.log"
    handle = log_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        [
            sys.executable,
            str(SIM / "launch_ui.py"),
            "--variant", variant,
            "--port", str(port),
            "--host", "127.0.0.1",
            "--no-browser",
        ],
        cwd=SIM,
        stdout=handle,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    wait_for_server(port, proc)
    return proc


def stop_server(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        proc.terminate()
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
        proc.wait(timeout=5)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["salamence", "glaceon_for_roserade_salamence"])
    ap.add_argument("--arms", nargs="+", default=[
        "team2_policy2", "team5_policy4", "team6_policy4",
        "team12_policy4", "team15_policy4", "team16_policy4", "team17_policy4",
    ])
    ap.add_argument("--seeds", type=int, default=500)
    ap.add_argument("--seed-base", type=int, default=20261127)
    ap.add_argument("--port-start", type=int, default=8101)
    args = ap.parse_args()

    TMP.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)

    arms: dict[str, tuple[str, str]] = {
        "team2_policy2": ("versions/teams/team2.json", "versions/policies/policy2.py"),
        "team5_policy4": ("versions/teams/team5.json", "versions/policies/policy4.py"),
        "team5_policy7": ("versions/teams/team5.json", "versions/policies/policy7.py"),
        "team5_policy8": ("versions/teams/team5.json", "versions/policies/policy8.py"),
        "team5_policy9": ("versions/teams/team5.json", "versions/policies/policy9.py"),
        "team5_policy10": ("versions/teams/team5.json", "versions/policies/policy10.py"),
        "team6_policy4": ("versions/teams/team6.json", "versions/policies/policy4.py"),
        "team12_policy4": ("versions/teams/team12.json", "versions/policies/policy4.py"),
        "team15_policy4": ("versions/teams/team15.json", "versions/policies/policy4.py"),
        "team16_policy4": ("versions/teams/team16.json", "versions/policies/policy4.py"),
        "team17_policy4": ("versions/teams/team17.json", "versions/policies/policy4.py"),
        "team18_policy4": ("versions/teams/team18.json", "versions/policies/policy4.py"),
        "team19_policy4": ("versions/teams/team19.json", "versions/policies/policy4.py"),
        "team20_policy4": ("versions/teams/team20.json", "versions/policies/policy4.py"),
        "team21_policy4": ("versions/teams/team21.json", "versions/policies/policy4.py"),
        "team23_policy4": ("versions/teams/team23.json", "versions/policies/policy4.py"),
        "team26_policy4": ("versions/teams/team26.json", "versions/policies/policy4.py"),
        "team33_policy4": ("versions/teams/team33.json", "versions/policies/policy4.py"),
        "team34_policy4": ("versions/teams/team34.json", "versions/policies/policy4.py"),
        "team37_policy4": ("versions/teams/team37.json", "versions/policies/policy4.py"),
    }

    summary_path = LOGS / "api_eval_random500_summary.json"
    if summary_path.is_file():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        summary.setdefault("variants", {})
    else:
        summary = {
            "seed_base": args.seed_base,
            "seed_count": args.seeds,
            "variants": {},
        }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    for variant_idx, variant in enumerate(args.variants):
        port = args.port_start + variant_idx
        seeds = make_seeds(args.seeds, args.seed_base, variant)
        print(f"START variant={variant} port={port} seeds={seeds[0]}..{seeds[-1]}", flush=True)
        proc = start_server(variant, port)
        summary["variants"][variant].setdefault("seeds", seeds)
        summary["variants"][variant]["port"] = port
        summary["variants"][variant].setdefault("arms", {})
        try:
            for label in args.arms:
                team_path, policy_path = arms[label]
                team = load_team(ROOT / team_path)
                policy_code = (ROOT / policy_path).read_text(encoding="utf-8")
                payload = {
                    "team": team,
                    "seeds": seeds,
                    "variant": variant,
                    "policy_code": policy_code,
                    "parallel": True,
                }
                print(f"  START {label} {time.strftime('%T')}", flush=True)
                result = post_evaluate(port, payload)
                out_path = LOGS / f"api_eval_random500_{variant}_{label}.json"
                out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
                row = {
                    "team": team_path,
                    "policy": policy_path,
                    "wins": result.get("wins"),
                    "total_battles": result.get("total_battles"),
                    "win_rate": result.get("win_rate"),
                    "avg_turns_in_wins": result.get("avg_turns_in_wins"),
                    "first_faint_a_summary": result.get("first_faint_a_summary"),
                    "loss_count": len(result.get("losses", [])),
                    "losses": result.get("losses", []),
                    "log": str(out_path.relative_to(ROOT)),
                }
                summary["variants"][variant]["arms"][label] = row
                summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
                print(f"  DONE  {label}: {row['win_rate']}% ({row['wins']}/{row['total_battles']})", flush=True)
        finally:
            stop_server(proc)
        print(f"DONE variant={variant}", flush=True)

    print("API_RANDOM_BENCH_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
