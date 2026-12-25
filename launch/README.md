# Should a discovery-kit buyer get a coupon?

Test one offer on one SKU, with a fixed price and a 48-hour launch window in India.
The unit of analysis is an assigned customer. The question is whether adding
a coupon to the same message changes contribution per customer.
No model key, remote service, synthetic persona database or Python runtime is required.

## Start

From the repository root with Node 22 or newer, run

```sh
npm ci --no-audit --no-fund
npm test
npm run build:pilot
```

Open `dist/launch.html` in a modern browser. You can copy this one file to an offline machine.
The full build also serves it at [/launch.html](http://127.0.0.1:8000/launch.html).
Use the same build to plan and read a pilot. Data lives in the browser tab.
Keep exports private. They include customer-level data even when the IDs are pseudonyms.
No integration sends messages or creates coupons.

## Decide whether to risk money first

**Start with one audience the brand already intends to contact.** Consider a fragrance
sample kit with a voluntary QR check-in. Record whether each person actually tried the
fragrance, picked it as a favourite or signed up for early access. Exclude promised
discounts, other live promotions and duplicate households before creating the audience.
Leave social followers anonymous until they opt in through the brand.

Use recent comparable launches for the full-price kept order rate. Enter the coupon rate
you could reasonably justify testing, and run a second, less optimistic scenario before
you freeze the plan. If the budget only works under wishful assumptions, stop.
Keep the cap within a pre-existing promotion budget. Blank assumptions are for rehearsal.

For example, assume a ₹1,499 product with ₹849 variable cost and a ₹150 coupon.

| Scenario | Contribution per kept order | Kept order rate | Expected contribution per person before contact |
| --- | ---: | ---: | ---: |
| Full price | ₹650 | 10% | ₹65 |
| Coupon at break-even | ₹500 | 13% | ₹65 |
| Coupon at a ₹15 gain | ₹500 | 16% | ₹80 |

With the same cost of contact, a 30% relative increase in orders can leave contribution
unchanged. A ₹15 hurdle requires **more than 16%** in this simplified example. Real
returns and fulfilment losses change the calculation. The app uses actual costs for
the final readout. It excludes fixed fees, longer-term sales, cannibalisation of other
products and purchases after the window. Consider these separately before expanding.

## Run the pilot

1. Choose **New pilot** and download both templates. Remove the example rows. Use
   opaque text IDs, exact headers, UTF-8, plain decimal INR and dates as YYYY-MM-DD.
   Preserve IDs as text when using spreadsheets. Maximum 25 MB per CSV and 100,000 opt-ins.
2. Use one audience row per customer, with flags 0 or 1. `opt_in` must reflect permission
   for this campaign. `source` is kit, instagram, store or other. `tried` and `favourite`
   describe reported use of this SKU. `waitlist` is a signup for this SKU. Omit names,
   emails, phone numbers and handles. Recheck suppression lists at send time.
3. Supply historical purchases for the same brand with unique order IDs, customer IDs
   from the audience file, dates ordered and settled, status, payment and total discount.
   Only pre-launch settled purchases are eligible. Only kept orders inform the shortlist.
   The file is optional. Without it, repeat buyers cannot be identified.
4. Choose a single audience or test all three. Groups are mutually exclusive in priority
   order. Two or more kept full-price purchases define regulars. Otherwise a favourite
   or waitlist signup defines product interest. Other opt-ins form the third group.
   The same planning assumptions apply to each selected group. Select one when base
   rates differ. The app shuffles within groups, forms pairs, then samples whole pairs
   up to the budget cap. One random member gets each offer. An odd person is left out.
5. Review counts and freeze once. Save plan JSON, assignments and the outcomes template.
   Archive the plan with a dated record before sending. The checksum detects accidental
   edits. It cannot prove timing or authenticity. A reload clears the tab. Never redraw
   groups to get a preferred answer. If any group is marked `REHEARSAL_ONLY`, use this
   plan for practice and plan a viable audience separately before spending.
6. Use the brand's own tools. Honour opt-outs and apply one non-transferable coupon per
   coupon recipient. Keep creative, timing, availability and delivery comparable. The
   maximum exposure equals one coupon and two contact costs per pair. It excludes stock,
   delivery and return expenses. Keep all assignments in the analysis, even unused codes
   and undelivered messages. Inspect delivery logs, concurrent offers and spillover.
   Stop if those invalidate the comparison.
7. Freeze the data after the order and return windows close. Choose **Open plan**,
   load the original JSON and import all outcomes once. Read the dates in IST.
   The local clock and your settlement confirmation are operational checks. Verify the
   actual launch, order and settlement timestamps independently.

## Reconcile with the order ledger

One row per assignment, including non-buyers. Keep the plan ID and customer ID.
Use only a simple one-unit SKU with one qualifying order per customer. Use the first
qualifying order during the two calendar days starting at 00:00 IST on launch day.

| Field | Rule |
| --- | --- |
| status | kept, returned, rto, cancelled or none. Kept means paid, delivered and beyond returns. RTO means returned to origin. |
| order_hour | Elapsed whole hour from launch, 0 to 47. Leave blank for none. |
| payment | prepaid at checkout or cod for cash on delivery. Leave blank for none. |
| discount_inr | Actual amount redeemed, either 0 or the plan coupon in the coupon arm. Use 0 for none. |
| variable_cost_inr | Enter COGS, packing, shipping, fees, return expenses and losses net of recoveries. Exclude coupon and contact. Enter 0 for none. |

Use the same tax basis for list price and costs. Reconcile the exported totals against
the merchant ledger. A flat contact cost applies to every assignment. If actual costs
depart materially from this design, or there are partial refunds, price changes,
mixed baskets or unresolved orders, do not use this version for a spending decision.

## Interpret the evidence

- **Planning.** Let M be price minus estimated cost, D discount, p and q assumed kept
  rates without and with coupon and H the required incremental contribution.
  Expected gain is q(M−D) − pM. The rough per-arm sample size is
  `ceil((2.4 + 0.842)² × [M²p(1−p) + (M−D)²q(1−q)] / (gain−H)²)`.
  This targets roughly 80% power for a gain above H under independent binary orders,
  fixed margins, full redemption on coupon orders and no costs on failures. It also
  requires 100 people and 20 expected kept orders per arm. These are practical floors.
  More variable costs, correlated customers and small samples can make the approximation poor.
- **Measurement.** Kept revenue equals price less actual discount. All other revenue is
  zero. Subtract actual variable costs and contact cost from every assignment.
  For each group, compare arm means using the coupon mean minus the full-price mean.
  Compute the unpooled standard error as the square root of the sum of the two
  sample variances divided by their respective sample sizes. Report the contrast ±
  2.4 standard errors. The multiplier rounds up the normal critical value for three
  two-sided comparisons with a [Bonferroni correction](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm).
  These simultaneous ranges are approximate. Repeated peeking, post-hoc segments and
  running many pilots until a result appears invalidate this interpretation.
- **Decision.** Hold with insufficient design size, fewer than 20 kept orders per arm,
  no coupon use on kept orders, zero variance or one observation explaining over 10%
  of an arm's variability. Only retest if the lower bound clears H and the coupon arm
  makes positive contribution. Prefer full price when the upper bound is negative and
  the full-price arm has positive contribution. Otherwise hold. Both arms get a message.
  This experiment cannot measure the value of sending a message versus silence.
- **Shortlist.** Compare the top fifth of the full-price arm by two fixed rules.
  The first ranks by favourite plus waitlist flags, then full-price purchases,
  prepaid purchases, kept orders, recency and ID. The benchmark uses kept orders,
  recency and ID. Count retained prepaid purchases within 12 and 48 hours. This
  descriptive check shares customers between lists. There are no individual purchase
  probabilities, inferred income or causal claims about a particular person.

## Reproduce the checks

`npm test` runs the regression tests. `node launch/calibration.js` runs 1,000 seeded
synthetic single-group trials with 600 people per arm, a zero hurdle and equal
expected contribution. On the checked fixture, 984 held, 11 favoured a coupon and 5
favoured full price. The [example](example.js) deliberately covers a win, a loss and
a hold, including a shortlist that underperforms the simple rule. Neither exercise
establishes accuracy, incremental profit or market demand for a real brand.

For the optional browser check, install Python Playwright and its Chromium browser,
then run `python launch/browser_check.py` from the repository root after building.
Set `CHROMIUM_BIN` to use a local Chromium executable. The test imports 1,000 fictional
opt-ins, checks a budget warning, issues 882 assignments, reloads the plan, advances
the test clock, reconciles both arm totals and checks that no HTTP requests occurred.
