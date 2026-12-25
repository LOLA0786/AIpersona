"""Only the fields used by the price screen cross the build/runtime boundary."""

import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, get_args

Market = Literal["india", "uae", "nigeria", "kenya", "south-africa", "egypt"]
Category = Literal[
    "food",
    "beauty",
    "electronics",
    "fashion",
    "health",
    "fintech",
    "education",
    "entertainment",
]
CATEGORIES = get_args(Category)
CURRENCY = {
    "india": "INR",
    "uae": "AED",
    "nigeria": "NGN",
    "kenya": "KES",
    "south-africa": "ZAR",
    "egypt": "EGP",
}
SIZES = {
    "india": 1000,
    "uae": 50000,
    "nigeria": 16899,
    "kenya": 9153,
    "south-africa": 12674,
    "egypt": 11266,
}
COLUMNS = ("market", "monthly_income", *CATEGORIES)
ROWS = Path(__file__).with_name("rows.csv")


@dataclass(frozen=True, slots=True)
class Profile:
    income: int  # whole local currency units / month
    interests: tuple[int, ...]

    def __post_init__(self):
        if self.income <= 0 or len(self.interests) != len(CATEGORIES):
            raise ValueError("Invalid profile income or category count")
        if any(not 0 <= value <= 100 for value in self.interests):
            raise ValueError("Invalid category interest")


def load_panels(source: Path = ROWS) -> dict[str, list[Profile]]:
    panels = {market: [] for market in CURRENCY}
    with source.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != list(COLUMNS):
            raise ValueError("Unexpected panel columns")
        for market, income, *values in rows:
            panels[market].append(Profile(int(income), tuple(map(int, values))))
    sizes = {k: len(v) for k, v in panels.items()}
    if sizes != SIZES:
        raise ValueError(f"Incomplete panel: {sizes}")
    return panels


def compare(
    profiles: list[Profile],
    category: Category,
    prices_minor: list[int],
    budget_bps: int,
    min_interest: int,
) -> dict:
    """Hold the cohort fixed. All prices are in hundredths of the local unit."""
    index = CATEGORIES.index(category)
    # income * 100 minor units * budget_bps / 10,000. Round down, never up.
    budgets = Counter(
        p.income * budget_bps // 100
        for p in profiles
        if p.interests[index] >= min_interest
    )
    results = []
    for price in sorted(prices_minor):
        count = sum(n for budget, n in budgets.items() if budget >= price)
        baseline = results[0]["in_budget"] if results else count
        results.append(
            {
                "price_minor": price,
                "in_budget": count,
                "lost_vs_lowest": baseline - count,
            }
        )
    return {
        "panel_size": len(profiles),
        "interested": sum(budgets.values()),
        "results": results,
    }
