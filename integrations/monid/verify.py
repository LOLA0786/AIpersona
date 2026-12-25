"""Check a local or deployed v2 API against the public comparison examples."""

import argparse
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def request(base, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = Request(base.rstrip("/") + path, data, {"Content-Type": "application/json"})
    with urlopen(req, timeout=65) as response:
        payload = json.load(response)
    if payload.get("engine") != "aipersona-budget-v2":
        raise ValueError("The endpoint did not return the panel engine")
    return payload


def verify(base):
    catalog = request(base, "/v2/markets")
    expected = {
        "india": ("INR", 1000),
        "uae": ("AED", 50000),
        "nigeria": ("NGN", 16899),
        "kenya": ("KES", 9153),
        "south-africa": ("ZAR", 12674),
        "egypt": ("EGP", 11266),
    }
    if (
        len(catalog["markets"]) != len(expected)
        or {
            row["market"]: (row["currency"], row["panel_size"])
            for row in catalog["markets"]
        }
        != expected
    ):
        raise ValueError("Country panels differ from the connector fixtures")
    prices = [29900, 34900, 39900]
    body = {
        "market": "india",
        "currency": "INR",
        "category": "food",
        "prices_minor": prices,
    }
    report = request(base, "/v2/price-test", body)
    if (
        report["interested"] != 428
        or report["panel_size"] != 1000
        or report["results"]
        != [
            {"price_minor": p, "in_budget": n, "lost_vs_lowest": 310 - n}
            for p, n in zip(prices, [310, 279, 260], strict=True)
        ]
    ):
        raise ValueError("The reference price counts changed")
    reversed_body = {
        **body,
        "prices_minor": prices[::-1],
        "min_interest": 60,
        "budget_bps": 100,
    }
    if report != request(base, "/v2/price-test", reversed_body):
        raise ValueError("Results depend on order or implicit defaults")
    try:
        request(base, "/v2/price-test", {**body, "currency": "AED"})
    except HTTPError as error:
        if error.code != 422:
            raise
    else:
        raise ValueError("The endpoint accepted a currency mismatch")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="API origin, e.g. http://127.0.0.1:8000")
    args = parser.parse_args()
    try:
        verify(args.base)
    except (ValueError, KeyError, TypeError, URLError, TimeoutError) as exc:
        raise SystemExit(
            f"Hold submission. The v2 checks failed at {args.base} ({exc})."
        ) from exc
    print(
        "Verified six country panels, the India comparison, reversed prices and HTTP 422."
    )
