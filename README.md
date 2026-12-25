# AIpersona

**Does a coupon earn more than it costs?**

[Launch pilot](launch/README.md) compares the same product message at full price
and with one coupon. Use opted-in customer IDs, reserve a random full-price
group and reconcile paid orders, returns and failed deliveries. The offline
report shows when to keep full price, retest the coupon or hold the decision.

With Node.js 22 or newer, build the standalone pilot from the repo root.

```sh
npm ci --no-audit --no-fund
npm test
npm run build:pilot
```

Open `dist/launch.html` locally. **Example report** uses invented fragrance orders.
**New pilot** includes CSV templates. Your files stay in the browser.
The [pilot guide](launch/README.md) explains the cost calculation, assignment
and limits. The shortlist uses transparent rules and has no demonstrated advantage
on real customer data.

## Explore prices with synthetic panels

**How many shoppers fall outside a fixed budget if you raise a price from ₹299 to ₹399?**

AIpersona compares up to five prices on the same synthetic consumer panel.
Pick a market, a category and the share of monthly income available for one purchase.
Use the result to pick prices for a customer experiment.

[Run locally](#run-locally) · [API reference](docs/API.md) · [Monid connector](integrations/monid/README.md) · [Calculation](panel/model.py)

![Price comparison for the India food panel, with adjustable assumptions and JSON export](docs/price-comparison.png)

## What the numbers mean

In the India panel, 428 of 1,000 profiles have a food interest score of at least
60 out of 100. If each can spend 1% of monthly income on one purchase, the
same 428 profiles give these results.

| Price | Meet both criteria | Share of full panel | Fewer than at ₹299 |
| ---: | ---: | ---: | ---: |
| ₹299 | 310 | 31.0% | 0 |
| ₹349 | 279 | 27.9% | 31 |
| ₹399 | 260 | 26.0% | 50 |

### What to test next

Does the higher price change actual checkout conversion enough to offset
the extra ₹100 per sale? Run a controlled price experiment with real shoppers.
The 50 profiles above count a change in budget fit. They do not represent lost customers.

## Run locally

With Python 3.10+ and Node.js 22 installed, run the following from a checkout
containing the three datasets. The first build reads 100,992 JSON files.

```sh
sh run.sh
```

Open [the comparison](http://127.0.0.1:8000), [launch pilot](http://127.0.0.1:8000/launch.html) or [interactive API docs](http://127.0.0.1:8000/docs).
The app runs on your machine without a model key or customer data.
For an API-only install, see the [Python quickstart](docs/API.md#start-the-api).

```sh
curl -fsS http://127.0.0.1:8000/v2/price-test \
  -H 'Content-Type: application/json' \
  -d '{"market":"india","currency":"INR","category":"food","prices_minor":[29900,34900,39900]}'
```

The API takes prices in hundredths of the currency unit. The interface takes
ordinary prices. Both use the same calculation.

## What is in the panel?

| Market | Currency | Synthetic profiles |
| --- | --- | ---: |
| India | INR | 1,000 |
| UAE | AED | 50,000 |
| Nigeria | NGN | 16,899 |
| Kenya | KES | 9,153 |
| South Africa | ZAR | 12,674 |
| Egypt | EGP | 11,266 |
| **Total** | | **100,992** |

The [builder](panel/build.py) reads the [India](data/production_personas),
[UAE](vaults/uae_50k) and [four African country](vaults/africa_50k) datasets.
It checks identifiers, currencies and panel sizes before writing the runtime
data. The API only needs market, monthly income and eight interest scores.

The generators assign synthetic traits. The panels have no population
weights or observed purchase outcomes. They cannot establish market size,
adoption, trust, creditworthiness or an optimal price. Category interest is
a generated score, independent of product copy.

## Verify the build

```sh
.venv/bin/python -m pip install -r panel/test-requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python integrations/monid/verify.py http://127.0.0.1:8000
```

The last command checks a running API. The tests build a fresh panel from
source and check currency mismatches, exact rounding, ordering and the counts above.

## Integration status

The [Monid patch](integrations/monid/README.md) targets v2 and is pending hosted
verification. The earlier [v1 service](https://github.com/LOLA0786/aipersona-api)
uses seeded demo values. Its scores are incompatible with panel counts.

Earlier simulators, data connectors and research modules remain in
[src](src). [Archived documents](docs/archive) describe earlier experiments
and commercial proposals. The v2 service has no dependency on those modules.
