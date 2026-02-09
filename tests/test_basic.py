from src import analysis


def test_compute_win_rates_empty():
    assert analysis.compute_win_rates([]) == {}


def test_compute_win_rates_simple():
    games = [{"winner_role": "liberal"}, {"winner_role": "fascist"}, {"winner_role": "liberal"}]
    rates = analysis.compute_win_rates(games)
    assert rates["liberal"] == 2 / 3
    assert rates["fascist"] == 1 / 3
