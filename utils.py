import unicodedata
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import riot_api

CENTRAL_TZ = ZoneInfo("America/Chicago")


def parse_riot_id(riot_id):
    """Takes in a riot ID (gamename#tag) splits and cleans. Returns game_name and tag_line"""
    riot_id = "".join(char for char in riot_id if unicodedata.category(char) != "Cf")
    game_name, tag_line = riot_id.split("#")
    tag_parts = tag_line.split()
    if len(tag_parts) > 1:
        tag_line, queue_type = tag_parts
        return (game_name, tag_line, queue_type)
    return (game_name, tag_line, riot_api.DEFAULT_QUEUE)


def parse_changelog(text):
    """Returns the newest version and its notes from the changelog text"""
    version = None
    notes = []
    for line in text.splitlines():
        if line.startswith("## ["):
            if version is not None:
                break
            version = line[line.index("[") + 1 : line.index("]")]
            continue
        if version is not None:
            notes.append(line)
    if version is None:
        return None
    return version, "\n".join(notes).strip()


def period_start(period):
    """Returns the UTC time when the current Central day, week (Sunday), or month began"""
    start = datetime.now(CENTRAL_TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    if period == "week":
        start -= timedelta(days=(start.weekday() + 1) % 7)
    elif period == "month":
        start = start.replace(day=1)
    return start.astimezone(timezone.utc)
