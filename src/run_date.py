"""The date a weekly update is labeled with.

GitHub's scheduled runs fire hours late (the Tuesday 14:00 UTC cron has landed
as late as Wednesday evening), and runners are on UTC, so datetime.now() stamped
graphs a day ahead. The label is the most recent Tuesday in US Central time;
weekly_update.py passes an explicit date to the plot scripts via HOOPSGRAPHS_DATE.
"""

import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

CENTRAL = ZoneInfo("America/Chicago")
TUESDAY = 1


def default_run_date() -> datetime:
    """Most recent Tuesday (today if Tuesday) in US Central, as a naive midnight datetime."""
    today = datetime.now(CENTRAL).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
    return today - timedelta(days=(today.weekday() - TUESDAY) % 7)


def run_date() -> datetime:
    """The update's label date: HOOPSGRAPHS_DATE (YYYY-MM-DD) if set, else default_run_date()."""
    env = os.environ.get("HOOPSGRAPHS_DATE")
    return datetime.strptime(env, "%Y-%m-%d") if env else default_run_date()
