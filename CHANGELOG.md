# Changelog

## [1.0.0] - 2026-12-22

### Added

- `!rank Name#Tag [queue]` shows a player's current rank, with solo as the default queue
- `!leaderboard` shows the server's leaderboard with 1 day, 7 day, 30 day and all time LP changes
- `!leaderboard add Name#Tag` and `!leaderboard remove Name#Tag`
- `!leaderboard subscribe` posts the leaderboard daily at 11 AM and 11 PM Central
- Release notes post to subscribed channels when a new version goes live
- Ranks refresh automatically every 20 minutes
- Docker image on Docker Hub
- pytest suite and GitHub Actions CI
- All time LP change now counts from each player's season peak, added by hand from OP.GG
