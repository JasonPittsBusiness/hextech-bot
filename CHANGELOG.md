# Changelog

## [1.0.0] - 2026-12-22

Hextech Bot's first official release! 🎉 From now on, the bot posts its release notes here whenever a new version goes live.

### Added

- `!rank Name#Tag [queue]` shows a player's current rank. Queue is optional: solo (default), flex, or 5s
- `!leaderboard` shows the server's leaderboard, sorted by rank, with LP changes for today, this week, this month and all time
- `!leaderboard add Name#Tag` and `!leaderboard remove Name#Tag`
- `!leaderboard subscribe` posts the leaderboard to the current channel every night at 11:55 PM Central
- `!help` lists every command
- Ranks refresh automatically every 20 minutes
- Release notes post to subscribed channels when a new version goes live

### Changed

- Leaderboard columns are now today, this week and this month instead of the last 1, 7 and 30 days
- Days start at midnight Central, weeks start on Sunday, and months start on the 1st
- The daily leaderboard posts once at 11:55 PM Central, so it covers the whole day, instead of twice at 11 AM and 11 PM
- All time LP change now counts from each player's season peak, added by hand from OP.GG
