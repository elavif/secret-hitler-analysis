"""Basic analysis helpers for Secret Hitler game logs.

This module provides small helpers to load and compute simple statistics.
"""
from typing import List, Dict
import json

def load_game_logs(path: str) -> List[Dict]:
    """Load a newline-delimited JSON log file of games.

    Returns a list of game dicts.
    """
    games = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            games.append(json.loads(line))
    return games


def compute_win_rates(games: List[Dict]) -> Dict[str, float]:
    """Compute simple win rates for each role.

    Expects each game dict to have `winner_role` key.
    """
    counts = {}
    total = 0
    for g in games:
        role = g.get("winner_role")
        if not role:
            continue
        counts[role] = counts.get(role, 0) + 1
        total += 1
    if total == 0:
        return {}
    return {role: cnt / total for role, cnt in counts.items()}


if __name__ == "__main__":
    print("Run functions from this module or import into notebooks")
