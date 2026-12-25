# Price comparison API · v2

[Overview](../README.md) · [FastAPI routes](../panel/api.py) · [Method](../panel/model.py) · [Monid](../integrations/monid/README.md)

## Start the API

Python 3.10+ is sufficient. Run from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r panel/requirements.txt
.venv/bin/python -m panel.build
.venv/bin/python -m uvicorn panel.api:app --host 127.0.0.1 --port 8000
```

The local server exposes [OpenAPI](http://127.0.0.1:8000/openapi.json) and
[interactive documentation](http://127.0.0.1:8000/docs). No credentials are
required. Keep the local service on loopback. A public deployment needs its own
traffic limits and a decision on access and pricing.

## Discover markets

`GET /health` loads the projection and reports the engine and total profile
count. `GET /v2/markets` returns the market, currency and panel size for each
country, and the eight available categories. Use one country per request.
There is no pooled Africa currency or exchange-rate conversion.

## Compare prices

`POST /v2/price-test` accepts a JSON object. Every key outside this table is
rejected. Do not send personal information.

| Field | Contract |
| --- | --- |
| `market` | Required. `india`, `uae`, `nigeria`, `kenya`, `south-africa` or `egypt`. |
| `currency` | Required. The exact three-letter code returned for that market. |
| `category` | Required. `food`, `beauty`, `electronics`, `fashion`, `health`, `fintech`, `education` or `entertainment`. |
| `prices_minor` | Required. One to five distinct integers from 1 through 1,000,000,000 in hundredths of the currency unit. |
| `budget_bps` | Integer from 1 through 10,000. Defaults to 100, meaning 1% of monthly income. |
| `min_interest` | Integer from 0 through 100, inclusive. Defaults to 60. Zero includes everyone. |

```json
{"market":"india","currency":"INR","category":"food","prices_minor":[29900,34900,39900]}
```

A successful response returns HTTP 200.

```json
{
  "engine": "aipersona-budget-v2",
  "scope": "Synthetic profiles. Counts measure budget fit under your assumptions, not purchases.",
  "market": "india",
  "currency": "INR",
  "category": "food",
  "budget_bps": 100,
  "min_interest": 60,
  "panel_size": 1000,
  "interested": 428,
  "results": [
    {"price_minor": 29900, "in_budget": 310, "lost_vs_lowest": 0},
    {"price_minor": 34900, "in_budget": 279, "lost_vs_lowest": 31},
    {"price_minor": 39900, "in_budget": 260, "lost_vs_lowest": 50}
  ]
}
```

Invalid inputs, duplicate prices or the wrong currency return HTTP 422 with
a `detail` array. Correct the request before retrying. An unavailable or
incomplete dataset prevents the run. There is no fallback to generated scores.

## How the counts are computed

1. Take every profile in the selected country. Read personal monthly income in
   INR for India, monthly AED income for the UAE, or monthly local income for
   the other countries. All source income fields are whole currency units.
2. Keep profiles whose category interest is at least `min_interest`. This is
   the `interested` count. An interest score of 60 has no probability meaning.
3. Compute each budget in minor units as
   `floor(income × budget_bps / 100)`. Count every budget greater than or equal
   to the candidate price. These are the `in_budget` profiles.
4. Sort by price. Subtract each count from the first count to get
   `lost_vs_lowest`. The chart divides each count by the full country panel.

For example, ₹34,900 a month at 100 basis points covers ₹349 exactly.
A price of ₹349.01 puts that profile over budget. Raising the price cannot
increase the count. Changing the budget assumption can change the answer.
The inputs measure a category and a spending limit only. Product benefits,
alternatives, brands, household obligations and observed sales are outside
this calculation.

## Container

```sh
docker build -t aipersona-panel .
docker run --rm -p 127.0.0.1:8000:8000 aipersona-panel
```

The default image serves the UI and v2 API. The data stage checks all six
panels. Only the numeric projection, application code and compiled UI reach
the runtime image. The earlier smoke-test Dockerfile remains in
[Dockerfile.legacy](../Dockerfile.legacy).
