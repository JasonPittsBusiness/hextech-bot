import pytest
import pytest_asyncio
import database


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
async def test_rank_history_falls_back_to_oldest(db):
    await database.insert_rank_history("p1", "RANKED_SOLO_5x5", "GOLD", "II", 50)
    assert await database.get_rank_history("p1", "RANKED_SOLO_5x5", 24) == (
        "GOLD",
        "II",
        50,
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
