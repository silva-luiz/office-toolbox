"""State holiday seed data (data/state_holidays.csv)."""

import csv
from pathlib import Path

SEED_FILE = Path(__file__).parent / "data" / "state_holidays.csv"


def load_state_holidays() -> list[dict[str, str | int]]:
    with SEED_FILE.open(encoding="utf-8", newline="") as file:
        return [
            {
                "uf": row["uf"],
                "month": int(row["month"]),
                "day": int(row["day"]),
                "name": row["name"],
                "source": row["source"],
            }
            for row in csv.DictReader(file)
        ]
