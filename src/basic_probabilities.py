"""Basic probability helpers for Secret Hitler policy analysis.

This module contains small, focused functions for computing probabilities
related to the Secret Hitler policy deck, suitable for quick analysis and
copy-paste-friendly table outputs.

Provided utilities:
- `fascist_win_prob(...)` : DP computation of fascist win probability when the
  remaining deck is drawn until one team reaches its policy threshold (topdecking).
- `prob_next_three_fascist(...)` : hypergeometric probability the next three
  draws are all fascist.
- Several table/TSV/grid helpers: `fascist_prob_table`, `fascist_prob_tsv`,
  `fascist_combo_tsv`, `fascist_combo_grid_tsv` for producing outputs suitable
  for Google Sheets/Slides.

"""
from typing import List, Dict
import json
from functools import lru_cache



def fascist_win_prob(
    l_played: int,
    f_played: int,
    deck_liberal: int = 6,
    deck_fascist: int = 11,
    liberal_win: int = 5,
    fascist_win: int = 6,
) -> float:
    """Return probability that fascists win by randomly drawing the remaining policy deck.

    Defaults model the typical Secret Hitler policy deck: 6 liberal and 11
    fascist cards, with liberal victory at 5 enacted policies and fascist
    victory at 6 enacted policies.
    """
    need_l = liberal_win - l_played
    need_f = fascist_win - f_played
    rem_l = max(0, deck_liberal - l_played)
    rem_f = max(0, deck_fascist - f_played)

    @lru_cache(maxsize=None)
    def _p(r_l: int, r_f: int, need_lrem: int, need_frem: int) -> float:
        if need_lrem <= 0:
            return 0.0
        if need_frem <= 0:
            return 1.0
        if r_l <= 0 and r_f <= 0:
            return 0.0

        total = r_l + r_f
        prob = 0.0
        if r_l > 0:
            prob += (r_l / total) * _p(r_l - 1, r_f, need_lrem - 1, need_frem)
        if r_f > 0:
            prob += (r_f / total) * _p(r_l, r_f - 1, need_lrem, need_frem - 1)
        return prob

    return float(_p(rem_l, rem_f, need_l, need_f))


def fascist_prob_table(
    deck_liberal: int = 6,
    deck_fascist: int = 11,
    liberal_win: int = 5,
    fascist_win: int = 6,
    show_percent: bool = True,
) -> str:
    """Return a formatted table (string) of fascist win probabilities.

    Rows correspond to `l_played` from 0..liberal_win-1 and columns to
    `f_played` from 0..fascist_win-1. Cells show the probability that
    fascists win under random draws from the remaining deck.
    """
    f_cols = list(range(0, fascist_win))
    l_rows = list(range(0, liberal_win))

    def fmt(p: float) -> str:
        return f"{p*100:5.1f}%" if show_percent else f"{p:.3f}"

    col_width = 6
    header = "L\\F".rjust(4) + " " + " ".join(str(f).rjust(col_width) for f in f_cols)
    lines = [header]

    for l in l_rows:
        row = [str(l).rjust(3)]
        for f in f_cols:
            if l >= liberal_win:
                cell = fmt(0.0)
            elif f >= fascist_win:
                cell = fmt(1.0)
            else:
                p = fascist_win_prob(l_played=l, f_played=f, deck_liberal=deck_liberal, deck_fascist=deck_fascist, liberal_win=liberal_win, fascist_win=fascist_win)
                cell = fmt(p)
            row.append(cell.rjust(col_width))
        lines.append(" ".join(row))

    return "\n".join(lines)


def fascist_prob_tsv(
    deck_liberal: int = 6,
    deck_fascist: int = 11,
    liberal_win: int = 5,
    fascist_win: int = 6,
    show_percent: bool = True,
) -> str:
    """Return a TSV string of fascist win probabilities suitable for Google Sheets.

    The output is tab-separated with the first column being `l_played` and the
    first row being headers for `f_played`. Values are percentages (e.g. "42.9%")
    by default, or decimals if `show_percent` is False.
    """
    f_cols = list(range(0, fascist_win))
    l_rows = list(range(0, liberal_win))

    def fmt(p: float) -> str:
        return f"{p*100:.1f}%" if show_percent else f"{p:.6f}"

    parts = []
    # header row
    header = [""] + [str(f) for f in f_cols]
    parts.append("\t".join(header))

    for l in l_rows:
        row = [str(l)]
        for f in f_cols:
            if l >= liberal_win:
                cell = fmt(0.0)
            elif f >= fascist_win:
                cell = fmt(1.0)
            else:
                p = fascist_win_prob(
                    l_played=l,
                    f_played=f,
                    deck_liberal=deck_liberal,
                    deck_fascist=deck_fascist,
                    liberal_win=liberal_win,
                    fascist_win=fascist_win,
                )
                cell = fmt(p)
            row.append(cell)
        parts.append("\t".join(row))

    return "\n".join(parts)


def prob_next_three_fascist(
    l_played: int,
    f_played: int,
    deck_liberal: int = 6,
    deck_fascist: int = 11,
) -> float:
    """Probability that the next three drawn policies are all fascist.

    This computes the hypergeometric probability of drawing 3 fascist cards
    without replacement from the remaining deck after `l_played` and
    `f_played` policies have already been enacted.

    Returns 0.0 if fewer than 3 cards remain in total or fewer than 3 fascist
    cards remain.
    """
    rem_l = max(0, deck_liberal - l_played)
    rem_f = max(0, deck_fascist - f_played)
    total = rem_l + rem_f
    if rem_f < 3 or total < 3:
        return 0.0

    # compute C(rem_f,3) / C(total,3)
    from math import comb

    return comb(rem_f, 3) / comb(total, 3)


def fascist_combo_tsv(
    deck_liberal: int = 6,
    deck_fascist: int = 11,
    liberal_win: int = 5,
    fascist_win: int = 6,
    show_percent: bool = True,
) -> str:
    """Return TSV rows for every (l_played, f_played) combo.

    Columns: `l_played`, `f_played`, `fascist_win`, `three_fascist`.
    Values are percentages by default (e.g. "42.9%") and the output is
    tab-separated for easy copy/paste into Google Sheets.
    """
    def fmt(p: float) -> str:
        return f"{p*100:.1f}%" if show_percent else f"{p:.6f}"

    parts = []
    parts.append("l_played\tf_played\tfascist_win\tthree_fascist")

    for l in range(0, liberal_win):
        for f in range(0, fascist_win):
            # skip impossible states where someone already won
            if l >= liberal_win or f >= fascist_win:
                continue
            p_win = fascist_win_prob(
                l_played=l,
                f_played=f,
                deck_liberal=deck_liberal,
                deck_fascist=deck_fascist,
                liberal_win=liberal_win,
                fascist_win=fascist_win,
            )
            p_three = prob_next_three_fascist(
                l_played=l, f_played=f, deck_liberal=deck_liberal, deck_fascist=deck_fascist
            )
            parts.append("\t".join([str(l), str(f), fmt(p_win), fmt(p_three)]))

    return "\n".join(parts)


def fascist_combo_grid_tsv(
    deck_liberal: int = 6,
    deck_fascist: int = 11,
    liberal_win: int = 5,
    fascist_win: int = 6,
    show_percent: bool = True,
) -> str:
    """Return a TSV grid: rows=`l_played`, cols=`f_played`.

    Each cell contains `three_fascist` (percent by default),
    tab-separated so you can paste the whole block into Google Sheets.
    """
    f_cols = list(range(0, fascist_win))
    l_rows = list(range(0, liberal_win))

    def fmt(p: float) -> str:
        if show_percent:
            return f"{p*100:.1f}%"
        return f"{p:.6f}"

    parts = []
    # header
    header = ["L\\F"] + [str(f) for f in f_cols]
    parts.append("\t".join(header))

    for l in l_rows:
        row = [str(l)]
        for f in f_cols:
            # Show only probability that next three draws are all fascist
            if l >= liberal_win or f >= fascist_win:
                cell = fmt(0.0)
            else:
                p_three = prob_next_three_fascist(
                    l_played=l, f_played=f, deck_liberal=deck_liberal, deck_fascist=deck_fascist
                )
                cell = fmt(p_three)
            row.append(cell)
        parts.append("\t".join(row))

    return "\n".join(parts)


if __name__ == "__main__":
    print(fascist_combo_grid_tsv())
