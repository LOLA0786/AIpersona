"""The v2 service accepts only structured, non-identifying scenario inputs."""

from functools import lru_cache
from typing import Annotated, Literal

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .model import CATEGORIES, CURRENCY, Category, Market, compare, load_panels

router = APIRouter(prefix="/v2")
ENGINE = "aipersona-budget-v2"
LIMIT = "Synthetic profiles. Counts measure budget fit under your assumptions, not purchases."
Price = Annotated[int, Field(gt=0, le=1_000_000_000)]


class MarketInfo(BaseModel):
    market: Market
    currency: str
    panel_size: int = Field(gt=0)


class Metadata(BaseModel):
    engine: Literal["aipersona-budget-v2"]
    scope: str


class Catalog(Metadata):
    categories: list[Category]
    markets: list[MarketInfo]


class PriceRow(BaseModel):
    price_minor: Price
    in_budget: int = Field(ge=0, description="Profiles meeting both thresholds.")
    lost_vs_lowest: int = Field(
        ge=0, description="Fewer matches than at the lowest submitted price."
    )


class Comparison(Metadata):
    market: Market
    currency: str
    category: Category
    budget_bps: int
    min_interest: int
    panel_size: int = Field(gt=0)
    interested: int = Field(ge=0)
    results: list[PriceRow] = Field(min_length=1, max_length=5)


class Scenario(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    market: Market
    currency: str = Field(
        pattern="^[A-Z]{3}$", description="Local currency from /v2/markets."
    )
    category: Category
    prices_minor: list[Price] = Field(
        min_length=1,
        max_length=5,
        description=(
            "Distinct prices in hundredths of the local currency. For ₹299 use 29900."
        ),
    )
    budget_bps: int = Field(
        default=100,
        ge=1,
        le=10000,
        description=(
            "Monthly income available for this purchase in basis points. 100 means 1%."
        ),
    )
    min_interest: int = Field(
        default=60,
        ge=0,
        le=100,
        description=(
            "Minimum synthetic category interest on a 0–100 scale, inclusive."
        ),
    )

    @model_validator(mode="after")
    def check_market_and_prices(self):
        if self.currency != CURRENCY[self.market]:
            raise ValueError(f"Use {CURRENCY[self.market]} for {self.market}")
        if len(set(self.prices_minor)) != len(self.prices_minor):
            raise ValueError("Prices must be distinct")
        return self


@lru_cache(maxsize=1)
def panels():
    return load_panels()


@router.get("/markets", response_model=Catalog)
def markets():
    """Return the actual loaded panel sizes, local currencies and common categories."""
    return {
        "engine": ENGINE,
        "scope": LIMIT,
        "categories": CATEGORIES,
        "markets": [
            {"market": k, "currency": CURRENCY[k], "panel_size": len(rows)}
            for k, rows in panels().items()
        ],
    }


@router.post("/price-test", response_model=Comparison)
def price_test(scenario: Scenario):
    """Count profiles that meet both thresholds at each candidate price."""
    result = compare(
        panels()[scenario.market],
        scenario.category,
        scenario.prices_minor,
        scenario.budget_bps,
        scenario.min_interest,
    )
    return {
        "engine": ENGINE,
        "scope": LIMIT,
        **scenario.model_dump(exclude={"prices_minor"}),
        **result,
    }


app = FastAPI(title="AIpersona · Price comparison", version="2.0.0")
app.include_router(router)


@app.get("/health")
def health():
    return {"engine": ENGINE, "profiles": sum(map(len, panels().values()))}
