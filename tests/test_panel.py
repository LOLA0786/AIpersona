import pytest
from fastapi.testclient import TestClient

from panel import api
from panel.build import build
from panel.model import CURRENCY, SIZES, Profile, compare, load_panels

BASE = {
    "market": "india",
    "currency": "INR",
    "category": "food",
    "prices_minor": [29900, 34900, 39900],
}


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    # Test a clean checkout, independent of a previously built rows.csv.
    path = tmp_path_factory.mktemp("data") / "rows.csv"
    assert build(path) == SIZES
    loaded = load_panels(path)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(api, "panels", lambda: loaded)
        with TestClient(api.app) as test_client:
            yield test_client


def test_panel_contract(client):
    assert client.get("/health").json()["profiles"] == 100992
    paths = client.get("/openapi.json").json()["paths"]
    for path, method, model in [
        ("/v2/markets", "get", "Catalog"),
        ("/v2/price-test", "post", "Comparison"),
    ]:
        response = paths[path][method]["responses"]["200"]["content"][
            "application/json"
        ]
        assert response["schema"]["$ref"].endswith("/" + model)
    meta = client.get("/v2/markets").json()
    assert {m["market"]: m["panel_size"] for m in meta["markets"]} == SIZES
    assert len(meta["categories"]) == 8
    assert meta["engine"] == "aipersona-budget-v2"
    report = client.post("/v2/price-test", json=BASE).json()
    assert report["panel_size"] == 1000 and report["interested"] == 428
    assert report["results"] == [
        {"price_minor": 29900, "in_budget": 310, "lost_vs_lowest": 0},
        {"price_minor": 34900, "in_budget": 279, "lost_vs_lowest": 31},
        {"price_minor": 39900, "in_budget": 260, "lost_vs_lowest": 50},
    ]
    assert (
        report
        == client.post(
            "/v2/price-test",
            json={
                **BASE,
                "prices_minor": [39900, 29900, 34900],
                "min_interest": 60,
                "budget_bps": 100,
            },
        ).json()
    )


@pytest.mark.parametrize("market", CURRENCY)
def test_each_country_counts_its_own_profiles(client, market):
    body = {
        **BASE,
        "market": market,
        "currency": CURRENCY[market],
        "min_interest": 0,
        "prices_minor": [1, 10000, 100000, 200000, 1000000000],
    }
    out = client.post("/v2/price-test", json=body).json()
    counts = [r["in_budget"] for r in out["results"]]
    assert counts[0] == out["interested"] == SIZES[market]
    assert counts == sorted(counts, reverse=True)
    assert counts[-1] == 0


@pytest.mark.parametrize(
    "change",
    [
        {"prices_minor": []},
        {"prices_minor": [1, 1]},
        {"prices_minor": [True]},
        {"prices_minor": [1000000001]},
        {"prices_minor": [0]},
        {"prices_minor": [-1]},
        {"prices_minor": [299.5]},
        {"prices_minor": [1, 2, 3, 4, 5, 6]},
        {"budget_bps": 0},
        {"budget_bps": 10001},
        {"min_interest": 101},
        {"category": "other"},
        {"currency": "AED"},
        {"market": "africa"},
        {"personas": 500},
        {"customer_id": "extra"},
    ],
)
def test_reject_unsupported_scenarios(client, change):
    assert client.post("/v2/price-test", json={**BASE, **change}).status_code == 422


def test_inclusive_thresholds_and_no_float_rounding():
    rows = [Profile(10001, (i,) * 8) for i in (59, 60, 61)]
    result = compare(rows, "food", [3334, 3333], 33, 60)
    assert result["interested"] == 2
    # 10001 * 0.33% = 33.0033 local units.
    assert compare(rows, "food", [3300, 3301], 33, 60)["results"] == [
        {"price_minor": 3300, "in_budget": 2, "lost_vs_lowest": 0},
        {"price_minor": 3301, "in_budget": 0, "lost_vs_lowest": 2},
    ]
    assert compare(rows, "food", [1], 100, 100)["interested"] == 0


def test_incomplete_panel_fails_closed(tmp_path):
    from panel.model import COLUMNS

    path = tmp_path / "partial.csv"
    path.write_text(",".join(COLUMNS) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Incomplete panel"):
        load_panels(path)
