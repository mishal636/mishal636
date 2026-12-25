"""Keeps the contribution streak alive.

Looks at the last few finished days (Riyadh time). Each day with no contributions gets a random
number of empty commits dated on that day; days with any contribution are left alone.
Looking back a few days covers a run that GitHub skipped or that failed.

    python3 scripts/streak.py --dry-run   (only says what it would do)
"""
import datetime as dt
import os
import random
import subprocess
import sys

from log import USER, fetch

RIYADH = dt.timezone(dt.timedelta(hours=3))
LOOKBACK = 3
MIN_COMMITS, MAX_COMMITS = 1, 7
EMAIL = f"117668933+{USER}@users.noreply.github.com"


def empty_days(days, today):
    """The finished days in the lookback window that the calendar shows with no contributions."""
    counts = dict(days)
    window = [(today - dt.timedelta(days=n)).isoformat() for n in range(LOOKBACK, 0, -1)]
    return [day for day in window if counts.get(day) == 0]


def commit_times(day):
    """A random number of times between 10:00 and 23:00 on that day, in order."""
    start = dt.datetime.combine(dt.date.fromisoformat(day), dt.time(10), RIYADH)
    seconds = random.sample(range(13 * 3600), random.randint(MIN_COMMITS, MAX_COMMITS))
    return [start + dt.timedelta(seconds=s) for s in sorted(seconds)]


def commit(when):
    stamp = when.isoformat()
    env = {**os.environ, "GIT_AUTHOR_NAME": USER, "GIT_AUTHOR_EMAIL": EMAIL,
           "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    subprocess.run(["git", "commit", "--quiet", "--allow-empty", "-m", "Keep the streak going"], env=env, check=True)


def main():
    dry_run = "--dry-run" in sys.argv
    days = fetch()
    print("Recent days:", days[-7:])
    empty = empty_days(days, dt.datetime.now(RIYADH).date())
    if not empty:
        print("No empty days, nothing to do")
    for day in empty:
        times = commit_times(day)
        print(f"{day} is empty: {len(times)} commit(s)" + (" (dry run)" if dry_run else ""))
        if not dry_run:
            for when in times:
                commit(when)


if __name__ == "__main__":
    main()
