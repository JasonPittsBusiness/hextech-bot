import pytest

import utils


def test_parse_riot_id():
    assert utils.parse_riot_id("faker#kr1") == ("faker", "kr1", "solo")


def test_parse_riot_id_with_queue():
    assert utils.parse_riot_id("faker#kr1 flex") == ("faker", "kr1", "flex")


def test_parse_riot_id_strips_invisible_characters():
    assert utils.parse_riot_id("\u2066Faker#KR1\u2069") == ("Faker", "KR1", "solo")


def test_parse_riot_id_no_hash():
    with pytest.raises(ValueError):
        utils.parse_riot_id("fakerkr1")
