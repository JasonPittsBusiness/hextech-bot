import pytest

from cogs import leaderboard


@pytest.mark.parametrize(
    "tier, rank, lp, expected",
    [
        ("IRON", "IV", 0, 0),
        ("IRON", "II", 50, 250),
        ("BRONZE", "IV", 0, 400),
        ("SILVER", "IV", 0, 800),
        ("GOLD", "IV", 0, 1200),
        ("PLATINUM", "IV", 0, 1600),
        ("EMERALD", "IV", 0, 2000),
        ("DIAMOND", "I", 99, 2799),
        ("MASTER", "I", 0, 2800),
        ("GRANDMASTER", "I", 300, 3100),
        ("CHALLENGER", "I", 1000, 3800),
    ],
)
def test_rank_value(tier, rank, lp, expected):
    assert leaderboard._get_rank_value(tier, rank, lp) == expected


@pytest.mark.parametrize(
    "higher, lower",
    [
        (("GOLD", "IV", 0), ("SILVER", "I", 99)),  # tier beats rank
        (("GOLD", "I", 0), ("GOLD", "II", 99)),  # rank beats LP
        (("GOLD", "II", 50), ("GOLD", "II", 49)),  # LP breaks ties
        (("IRON", "IV", 0), (None, None, None)),  # unranked is last
        (("CHALLENGER", "I", 0), ("GRANDMASTER", "I", 1500)),  # apex tier beats LP
    ],
)
def test_rank_sorter(higher, lower):
    higher_row = (None, None, *higher)
    lower_row = (None, None, *lower)
    assert leaderboard._rank_sorter(higher_row) > leaderboard._rank_sorter(lower_row)
