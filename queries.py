""" Read-only query function.These become agent's tools 
"""

import sqlite3 
from contextlib import closing
from datetime import datetime

from sensors import Reading, utc_now # Reading is the dataclass
from storage import DB_path

"""Read-only query functions. In Step 4, these become the agent's tools."""
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta

from sensors import Reading, utc_now
from storage import DB_path


def get_latest(sensor: str) -> Reading | None:
    """Return the most recent reading of one sensor, or None if there is none."""
    with closing(sqlite3.connect(DB_path)) as conn:
        # SQL: "newest row for this sensor, only one"
        row = conn.execute(
            "SELECT sensor, value, unit, timestamp FROM readings "
            "WHERE sensor = ? ORDER BY timestamp DESC LIMIT 1",
            (sensor,),
        ).fetchone()
    if row is None:
        return None
    return Reading(row[0], row[1], row[2], datetime.fromisoformat(row[3]))


def get_stats(sensor: str, hours: float = 1.0) -> dict | None:
    """Return min, max, avg and count for one sensor over the last N hours."""
    cutoff = utc_now() - timedelta(hours=hours)
    with closing(sqlite3.connect(DB_path)) as conn:
        # SQL: "calculate min/max/avg/count for this sensor since the cutoff"
        row = conn.execute(
            "SELECT MIN(value), MAX(value), AVG(value), COUNT(*) FROM readings "
            "WHERE sensor = ? AND timestamp >= ?",
            (sensor, cutoff.isoformat()),
        ).fetchone()
    minimum, maximum, average, count = row      # tuple unpacking
    if count == 0:
        return None
    return {
        "sensor": sensor,
        "hours": hours,
        "min": minimum,
        "max": maximum,
        "avg": round(average, 2),
        "count": count,
    }


def get_motion_events(hours: float = 1.0) -> list[str]:
    """Return ISO timestamps of all motion detections in the last N hours."""
    cutoff = utc_now() - timedelta(hours=hours)
    with closing(sqlite3.connect(DB_path)) as conn:
        # SQL: "all motion rows where motion was detected, since the cutoff, oldest first"
        rows = conn.execute(
            "SELECT timestamp FROM readings "
            "WHERE unit = 'motion' AND value = 1.0 AND timestamp >= ? "
            "ORDER BY timestamp",
            (cutoff.isoformat(),),
        ).fetchall()
    return [row[0] for row in rows]


if __name__ == "__main__":
    print(get_latest("living_room_temp"))
    print(get_stats("living_room_humidity", hours=1))
    print(get_motion_events(hours=1))
    print(get_latest("does_not_exist"))   # should print None, not crash