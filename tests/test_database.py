from datetime import timedelta

import aiosqlite
import pytest
import pytest_asyncio

import database
import utils

FMT = "%Y-%m-%d %H:%M:%S"


@pytest_asyncio.fixture
async def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "HEXTECH_DB", str(tmp_path / "test.db"))
    await database.init_db()


# Players
@pytest.mark.asyncio
async def test_get_missing_player(db):
    assert await database.get_player("Faker", "KR1") is None


@pytest.mark.asyncio
async def test_upsert_then_get_player(db):
    await database.upsert_player("p1", "Faker", "KR1")
    assert await database.get_player("Faker", "KR1") == ("p1", "Faker", "KR1")


@pytest.mark.asyncio
async def test_get_player_ignores_case(db):
    await database.upsert_player("p1", "Faker", "KR1")
    assert await database.get_player("faker", "kr1") == ("p1", "Faker", "KR1")


@pytest.mark.asyncio
async def test_upsert_player_updates_name(db):
    await database.upsert_player("p1", "Faker", "KR1")
    await database.upsert_player("p1", "Hide on bush", "KR1")
    assert await database.get_player("Hide on bush", "KR1") == (
        "p1",
        "Hide on bush",
        "KR1",
    )
    assert await database.get_player("Faker", "KR1") is None


# Ranks
@pytest.mark.asyncio
async def test_upsert_then_get_rank(db):
    await database.upsert_rank("p1", "RANKED_SOLO_5x5", "GOLD", "II", 50)
    assert await database.get_rank("p1", "RANKED_SOLO_5x5") == ("GOLD", "II", 50)


@pytest.mark.asyncio
async def test_upsert_rank_overwrites(db):
    await database.upsert_rank("p1", "RANKED_SOLO_5x5", "GOLD", "II", 50)
    await database.upsert_rank("p1", "RANKED_SOLO_5x5", "GOLD", "I", 10)
    assert await database.get_rank("p1", "RANKED_SOLO_5x5") == ("GOLD", "I", 10)


@pytest.mark.asyncio
async def test_get_rank_missing(db):
    assert await database.get_rank("p1", "RANKED_SOLO_5x5") is None


# Rank history
@pytest.mark.asyncio
async def test_rank_history_since_start(db):
    await database.insert_rank_history("p1", "RANKED_SOLO_5x5", "GOLD", "II", 50)
    assert await database.get_rank_history(
        "p1", "RANKED_SOLO_5x5", "2000-01-01 00:00:00"
    ) == ("GOLD", "II", 50)
    assert (
        await database.get_rank_history("p1", "RANKED_SOLO_5x5", "2999-01-01 00:00:00")
        is None
    )


@pytest.mark.asyncio
async def test_rank_history_empty(db):
    assert await database.get_rank_history("p1", "RANKED_SOLO_5x5", 24) is None


# Leaderboard
@pytest.mark.asyncio
async def test_insert_leaderboard_player_twice(db):
    assert await database.insert_leaderboard_player("p1", 123) == 1
    assert await database.insert_leaderboard_player("p1", 123) == 0


@pytest.mark.asyncio
async def test_delete_leaderboard_player(db):
    await database.insert_leaderboard_player("p1", 123)
    assert await database.delete_leaderboard_player("p1", 123) == 1
    assert await database.delete_leaderboard_player("p1", 123) == 0


@pytest.mark.asyncio
async def test_distinct_leaderboard_players(db):
    await database.insert_leaderboard_player("p1", 123)
    await database.insert_leaderboard_player("p1", 456)
    await database.insert_leaderboard_player("p2", 123)
    rows = await database.get_distinct_leaderboard_players()
    assert sorted(rows) == [("p1",), ("p2",)]


@pytest.mark.asyncio
async def test_leaderboard_players_unranked_still_listed(db):
    await database.upsert_player("p1", "Faker", "KR1")
    await database.insert_leaderboard_player("p1", 123)
    rows = await database.get_leaderboard_players(123)
    assert rows == [("Faker", "KR1", None, None, None, "p1")]


# Subscribed channels
@pytest.mark.asyncio
async def test_subscribe_channel_twice(db):
    assert await database.insert_subscribed_channel(123, 999) == 1
    assert await database.insert_subscribed_channel(123, 999) == 0
    assert await database.get_subscribed_channels() == [(123, 999)]

# Periods
async def add_history(puuid, tier, rank, lp, when):
    async with aiosqlite.connect(database.HEXTECH_DB) as db:
        await db.execute(
            """INSERT INTO rank_history (puuid, queue_type, tier, rank, league_points, updated_at)
            VALUES (?, 'RANKED_SOLO_5x5', ?, ?, ?, ?)""",
            (puuid, tier, rank, lp, when.strftime(FMT)),
        )
        await db.commit()


@pytest.mark.asyncio
async def test_periods_use_first_row_in_range(db):
    month = utils.period_start("month")
    day = utils.period_start("day")
    await add_history("p1", "SILVER", "I", 50, month - timedelta(days=5))
    await add_history("p1", "BRONZE", "I", 10, month + timedelta(seconds=1))
    await add_history("p1", "BRONZE", "I", 0, day + timedelta(minutes=1))
    await add_history("p1", "BRONZE", "I", 30, day + timedelta(minutes=30))

    today = await database.get_rank_history("p1", "RANKED_SOLO_5x5", day.strftime(FMT))
    this_month = await database.get_rank_history("p1", "RANKED_SOLO_5x5", month.strftime(FMT))
    assert today == ("BRONZE", "I", 0)
    assert this_month == ("BRONZE", "I", 10)


def test_period_starts_are_central_midnight():
    for period in ("day", "week", "month"):
        start = utils.period_start(period).astimezone(utils.CENTRAL_TZ)
        assert (start.hour, start.minute, start.second) == (0, 0, 0)
    assert utils.period_start("week").astimezone(utils.CENTRAL_TZ).weekday() == 6
    assert utils.period_start("month").astimezone(utils.CENTRAL_TZ).day == 1
