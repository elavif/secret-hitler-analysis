"""Monte Carlo simulation for the "libbing out" fascist strategy.

This module provides a simplified, self-contained simulation of Secret Hitler
under the "libbing out" strategy and exposes a small, well-named API for
running many trials.

API
---
- `simulate_game(n_players, seed=None) -> dict`: run one simplified game and
  return a result dict.
- `simulate_games(n_players, n_trials=20000, seed=None) -> dict`: run many
  trials and return summary statistics.

The implementation purposefully simplifies many game details to focus on the
policy-draw mechanics.
"""
from __future__ import annotations

import random
from math import comb
from typing import Dict, List, Optional, Tuple


def draw_cards(rem_l: int, rem_f: int, k: int) -> Tuple[List[str], int, int]:
    """Draw `k` cards without replacement from counts rem_l/rem_f.

    Returns a tuple: (drawn_cards_list, new_rem_l, new_rem_f).
    """
    deck = ["L"] * rem_l + ["F"] * rem_f
    k = min(k, len(deck))
    drawn = random.sample(deck, k)
    return drawn, rem_l - drawn.count("L"), rem_f - drawn.count("F")


def assign_roles(n_players: int) -> List[str]:
    """Return a shuffled list of roles: 'F' for fascist, 'L' for liberal."""
    n_fascists = (n_players - 1) // 2
    roles = ["F"] * n_fascists + ["L"] * (n_players - n_fascists)
    random.shuffle(roles)
    return roles


def simulate_game(n_players: int, seed: Optional[int] = None) -> Dict[str, int]:
    """Simulate one game using the simplified "libbing out" rules.

    Returns a dict with keys: 'winner' ('F' or 'L'), 'f_played', 'l_played'.
    """
    if seed is not None:
        random.seed(seed)

    # Deck and victory defaults
    rem_l, rem_f = 6, 11
    liberal_win, fascist_win = 5, 6

    roles = assign_roles(n_players)
    alive = list(range(n_players))

    l_played = 0
    f_played = 0
    topdeck_mode = False

    while True:
        # Victory checks
        if l_played >= liberal_win:
            return {"winner": "L", "f_played": f_played, "l_played": l_played}
        if f_played >= fascist_win:
            return {"winner": "F", "f_played": f_played, "l_played": l_played}

        if len(alive) <= 1:
            # Fallback: decide winner by current policy counts
            return {"winner": "F" if f_played > l_played else "L", "f_played": f_played, "l_played": l_played}

        pres, ch = random.sample(alive, 2)
        pres_role, ch_role = roles[pres], roles[ch]

        if topdeck_mode:
            drawn, rem_l, rem_f = draw_cards(rem_l, rem_f, 1)
            if not drawn:
                l_played += 1
                continue
            card = drawn[0]
            if card == "L":
                l_played += 1
            else:
                f_played += 1
                # If fascist president enacted and has assassination power, kill liberal
                if f_played >= 4 and pres_role == "F":
                    libs = [p for p in alive if roles[p] == "L" and p != pres]
                    if libs:
                        victim = random.choice(libs)
                        alive.remove(victim)
                        # remain in topdeck_mode
            continue

        # Normal 3-card draw
        drawn, rem_l, rem_f = draw_cards(rem_l, rem_f, 3)
        nF, nL = drawn.count("F"), drawn.count("L")

        # Three fascists drawn
        if nF == 3:
            f_played += 1
            if pres_role == "L":
                # liberal president kills a random other player
                victims = [p for p in alive if p != pres]
                if victims:
                    victim = random.choice(victims)
                    if roles[victim] == "F":
                        return {"winner": "L", "f_played": f_played, "l_played": l_played}
                    else:
                        alive.remove(victim)
                        topdeck_mode = True
                continue

            # fascist president with assassination power
            if pres_role == "F" and f_played >= 4:
                libs = [p for p in alive if roles[p] == "L" and p != pres]
                if libs:
                    victim = random.choice(libs)
                    alive.remove(victim)
                    topdeck_mode = True
                continue

            continue

        # Otherwise at least one liberal in the drawn set
        enforce_fascist = False

        # If 3+ fascists already played, fascist president may force fascist in specific cases
        if f_played >= 3 and pres_role == "F":
            if nF == 2 and nL == 1:
                enforce_fascist = True
            if pres_role == "F" and ch_role == "F" and nF == 1 and nL == 2:
                enforce_fascist = True

        if enforce_fascist:
            f_played += 1
            libs = [p for p in alive if roles[p] == "L" and p != pres]
            if libs:
                victim = random.choice(libs)
                alive.remove(victim)
                topdeck_mode = True
            continue

        # Default: enact liberal policy
        l_played += 1


def simulate_games(n_players: int, n_trials: int = 20000, seed: Optional[int] = None) -> Dict[str, object]:
    """Run `n_trials` simulations and return summary statistics.

    Returns a dict with keys: `n_players`, `n_trials`, `fascist_win_rate`, `wins`.
    """
    wins = {"F": 0, "L": 0}
    for i in range(n_trials):
        s = None if seed is None else seed + i
        res = simulate_game(n_players, seed=s)
        wins[res["winner"]] += 1

    fascist_win_rate = wins["F"] / n_trials
    return {"n_players": n_players, "n_trials": n_trials, "fascist_win_rate": fascist_win_rate, "wins": wins}


if __name__ == "__main__":
    for n in (5, 7, 9, 11):
        out = simulate_games(n, n_trials=20000)
        print(f"{n} players: fascist win rate = {out['fascist_win_rate']:.3f} ({out['wins']})")
