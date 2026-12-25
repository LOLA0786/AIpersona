"""Project only numeric traits from the three checked-in synthetic datasets."""

import csv
import json
from pathlib import Path

from .model import CATEGORIES, COLUMNS, CURRENCY, ROWS, Profile, load_panels

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ("data/production_personas", "IN-PER-*.json", "personal_income_inr", {"india"}),
    ("vaults/uae_50k/personas", "AE-PER-*.json", "monthly_income_aed", {"uae"}),
    (
        "vaults/africa_50k/personas",
        "AF-*.json",
        "monthly_income_local",
        {"nigeria", "kenya", "south-africa", "egypt"},
    ),
)


def build(destination: Path = ROWS):
    tmp = destination.with_suffix(".tmp")
    seen = set()
    try:
        with tmp.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(COLUMNS)
            for folder, pattern, field, markets in SOURCES:
                for file in sorted((ROOT / folder).glob(pattern)):
                    record = json.loads(file.read_text(encoding="utf-8"))
                    if record["persona_id"] != file.stem or file.stem in seen:
                        raise ValueError(
                            f"Unexpected or duplicate profile: {file.name}"
                        )
                    seen.add(file.stem)
                    identity = record["identity"]
                    market = identity["geo"]["country"].lower().replace(" ", "-")
                    income = identity["income"]
                    if market not in markets or (
                        field == "monthly_income_local"
                        and income["currency"] != CURRENCY[market]
                    ):
                        raise ValueError(f"Unexpected market or currency: {file.name}")
                    scores = record["pains_and_goals"]["category_interest"]
                    profile = Profile(
                        income[field], tuple(scores[k] for k in CATEGORIES)
                    )
                    writer.writerow([market, profile.income, *profile.interests])
        panels = load_panels(tmp)  # ensure deployment can read it before replacing
        tmp.replace(destination)
        return {market: len(rows) for market, rows in panels.items()}
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    print(build())
