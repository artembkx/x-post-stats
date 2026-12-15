#!/usr/bin/env python3
"""Track how your X (Twitter) posts perform, without the paid API.

    python3 x_post_stats.py yourhandle --days 14
    python3 x_post_stats.py yourhandle --csv stats.csv --json history.json

Reads the public timeline through the open fxtwitter API, keeps only your own posts
(no replies, no reposts), prints a ranked table (views, likes, reposts, replies,
likes per 1k views) and can save CSV and a JSON history that updates stats on every run,
so you can run it from cron and watch a post grow.
"""
import argparse
import csv
import datetime as dt
import json
import random
import re
import sys
import time
import urllib.request

API = 'https://api.fxtwitter.com/2/profile/{}/statuses?_={}'


def timeline(handle, tries=30):
    for _ in range(tries):  # the service sometimes answers 404 in streaks, retry with a cache buster
        try:
            req = urllib.request.Request(API.format(handle, random.randint(1, 10 ** 9)),
                                         headers={'User-Agent': 'curl/8'})
            return json.loads(urllib.request.urlopen(req, timeout=15).read()).get('results') or []
        except Exception:
            time.sleep(1)
    return None


def first_line(text, n=60):
    t = re.sub(r'\s+', ' ', (text or '').split('\n')[0]).strip()
    return t if len(t) <= n else t[:n - 1] + '…'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('handle')
    ap.add_argument('--days', type=int, default=7)
    ap.add_argument('--sort', choices=['views', 'likes', 'date', 'rate'], default='views')
    ap.add_argument('--csv')
    ap.add_argument('--json', help='history file, merged across runs')
    a = ap.parse_args()
    handle = a.handle.lstrip('@').lower()
    res = timeline(handle)
    if res is None:
        sys.exit('timeline unavailable, try again in a minute')
    since = time.time() - a.days * 86400
    rows = []
    for t in res:
        if ((t.get('author') or {}).get('screen_name', '').lower() != handle or t.get('replying_to')
                or t.get('reposted_by') or t.get('created_timestamp', 0) < since):
            continue
        views = (t.get('views') or 0)
        likes = t.get('likes') or 0
        rows.append({'id': t['id'],
                     'date': dt.datetime.fromtimestamp(t['created_timestamp']).strftime('%Y-%m-%d %H:%M'),
                     'views': views, 'likes': likes, 'reposts': t.get('reposts') or 0,
                     'replies': t.get('replies') or 0,
                     'rate': round(likes / views * 1000, 1) if views else 0.0,
                     'text': first_line(t.get('text'))})
    key = {'date': lambda r: r['date']}.get(a.sort, lambda r: r[a.sort])
    rows.sort(key=key, reverse=True)
    print(f'{"date":16} {"views":>10} {"likes":>7} {"rt":>5} {"re":>5} {"/1k":>6}  text')
    for r in rows:
        print(f'{r["date"]:16} {r["views"]:>10,} {r["likes"]:>7,} {r["reposts"]:>5} {r["replies"]:>5} '
              f'{r["rate"]:>6}  {r["text"]}')
    if rows:
        tv = sum(r['views'] for r in rows)
        print(f'\n{len(rows)} posts, {tv:,} views, median {sorted(r["views"] for r in rows)[len(rows) // 2]:,}')
    if a.csv:
        with open(a.csv, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ['id'])
            w.writeheader()
            w.writerows(rows)
    if a.json:
        try:
            hist = json.load(open(a.json))
        except Exception:
            hist = {}
        now = dt.datetime.now().isoformat(timespec='minutes')
        for r in rows:
            h = hist.setdefault(r['id'], {'date': r['date'], 'text': r['text'], 'checks': []})
            h['checks'].append([now, r['views'], r['likes']])
        json.dump(hist, open(a.json, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
