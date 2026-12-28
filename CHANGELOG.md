# Changelog

## Fixes

- Show the eyes of pets in the README graphics.
- Keep saved progress when Redis cannot be read.
- Stop the chat filter from censoring words such as "night".
- Expire saved pets after 180 days without a card request.
- Poll the game server less often.
- Share one walkable area between server and browser.
- Fall back to the GitHub API for the time zone.

## Reliability update

- Prevent duplicate events in one GitHub response from granting XP more than once.
- Ignore malformed and future-dated activity events when calculating XP, mood, weekly activity, and streaks.
- Bound API query size and parameter count to reject oversized requests early.
- Add defensive response headers to the SVG endpoint.
- Make the in-memory TTL cache safe for concurrent access and clean expired entries before eviction.
- Make the SVG CLI validate its arguments and provide a clear usage message.
- Expand automated coverage and run CI on Python 3.11, 3.12, and 3.13.
