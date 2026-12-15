# x-post-stats

See which of your X posts actually worked, in one table, without paying for the X API.

```bash
python3 x_post_stats.py yourhandle --days 14
```

Real numbers from my own account (post text and some columns trimmed here):

```
date                  views   likes    /1k  text
2026-12-06 13:16  1,482,877  20,067   13.5  post text …
2026-12-04 09:29  1,242,934  21,891   17.6  post text …
2026-12-09 12:39  1,110,234  13,799   12.4  post text …
2026-12-05 12:44    717,682  10,803   15.1  post text …

16 posts, 4,886,941 views, median 39,039
```

Why I built it: the native analytics hide the one thing I care about when planning the next post, a ranked list of hooks next to their views and like rate. Sorting by `/1k` (likes per 1,000 views) shows posts that the audience loved even when the algorithm didn't push them.

## Features

- own posts only (replies and reposts filtered out)
- sort by views, likes, date or like rate
- `--csv` export for sheets
- `--json` history: every run appends a `[time, views, likes]` check per post, so a cron job gives you growth curves
- no dependencies, standard library only, retries the flaky public endpoint automatically

## Run every 30 minutes (macOS / Linux)

```bash
*/30 * * * * /usr/bin/python3 /path/x_post_stats.py yourhandle --json ~/x-history.json > /dev/null
```

## Notes

Uses the public [fxtwitter](https://github.com/FixTweet/FxTwitter) API, read-only, public data only, no login, no posting.

## License

MIT
