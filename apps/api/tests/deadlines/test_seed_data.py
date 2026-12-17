from datetime import date

from toolbox_api.tools.deadlines.repository import UFS
from toolbox_api.tools.deadlines.seed import load_state_holidays


def test_seed_csv_valid() -> None:
    rows = load_state_holidays()

    assert len(rows) > 20
    seen: set[tuple[object, object, object]] = set()
    for row in rows:
        assert row["uf"] in UFS
        date(2024, int(row["month"]), int(row["day"]))  # raises if impossible
        assert str(row["name"]).strip()
        assert str(row["source"]).strip()
        key = (row["uf"], row["month"], row["day"])
        assert key not in seen, f"duplicate {key}"
        seen.add(key)


def test_seed_has_sao_paulo_constitutionalist_revolution() -> None:
    rows = load_state_holidays()

    assert {"uf": "SP", "month": 7, "day": 9}.items() <= next(
        r for r in rows if r["uf"] == "SP"
    ).items()
