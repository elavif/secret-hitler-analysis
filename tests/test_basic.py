import sys
from pathlib import Path

# Ensure project root is on sys.path so `src` package can be imported when running pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import basic_probabilities as analysis



def test_fascist_win_prob_edge_cases():
    # With the standard deck (6L,11F): if liberals need 1 (l_played=4)
    # there are 2 liberal and 11 fascist cards remaining => fascists win
    # only if the first 6 draws are all fascist: probability = 77/286.
    p = analysis.fascist_win_prob(l_played=4, f_played=5)
    assert p == 0.75

def test_prob_next_three_fascist():
    # full standard deck (6L,11F): probability = C(11,3)/C(17,3) = 165/680 = 33/136
    p = analysis.prob_next_three_fascist(l_played=0, f_played=0)
    assert abs(p - (33 / 136)) < 1e-12

    # after 4L and 2F played: rem_l=2, rem_f=9, total=11 -> C(9,3)/C(11,3)=84/165=28/55
    p2 = analysis.prob_next_three_fascist(l_played=4, f_played=2)
    assert abs(p2 - (28 / 55)) < 1e-12

    # insufficient fascist cards remaining
    p3 = analysis.prob_next_three_fascist(l_played=0, f_played=9)
    assert p3 == 0.0
