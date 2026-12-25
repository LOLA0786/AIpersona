import { test } from "node:test";
import assert from "node:assert/strict";
import { blankOutcomes, cohort, columns, outcomes, paise, profiles, templates } from "./data.js";
import {
  allocate,
  assignmentCSV,
  available,
  config,
  design,
  evaluate,
  priority,
  rankingCSV,
  readOn,
  restore,
} from "./engine.js";
import { example } from "./example.js";

const form = {
  sku: "SANDAL-10",
  price: "1499",
  coupon: "150",
  contact: "1",
  budget: "600000",
  start: "2026-01-01",
  days: "30",
  hurdle: "15",
  unit: "849",
  base: "10",
  target: "25",
};
const make = (changes = {}) => config({ ...form, ...changes }, "2025-12-31");
const audience = (lines) => columns.audience + "\n" + lines;
const orders = (lines) => columns.orders + "\n" + lines;
const load = (a = templates.audience, o = templates.orders) =>
  profiles(a, o, form.start, "2025-12-31");
const getPlan = () => allocate(make(), load());
const settled = { asOf: "2026-02-02", settled: true };
const none = "none,,,0,0";
function ledger(plan, fill) {
  return [columns.outcomes, ...plan.people.map((p, i) => [plan.id, p.id, fill(p, i)].join(","))]
    .join("\n");
}
test("paise, dates and caps reject silent coercion", () => {
  assert.equal(paise("1.09"), 109);
  for (const text of ["", "-1", "0.001", "1e3", "NaN", "1,000", "Infinity", "22."]) {
    assert.throws(() => paise(text));
  }
  for (
    const change of [
      { start: "2025-12-31" },
      { start: "2026-02-30" },
      { budget: "151.99" },
      { coupon: "1499" },
      { target: "100" },
      { days: "0" },
      { sku: "=formula" },
    ]
  ) {
    assert.throws(() => make(change));
  }
  assert.equal(readOn(make()), "2026-02-02");
});
test("planning thresholds include the minimum profit hurdle and response variance", () => {
  const d = design(make());
  assert.equal(d.threshold, .16);
  assert.equal(d.gain, 6000);
  assert.equal(d.needed, 441);
  assert.equal(design(make({ target: "16" })).needed, Infinity);
  assert.equal(design(make({ unit: "1349" })).needed, Infinity);
  assert.equal(design(make({ base: "", target: "", unit: "" })).needed, Infinity);
});
test("opt-outs, quoted tokens, failed and discounted orders", () => {
  const pool = load(
    "\uFEFF" + templates.audience.replace("AP001", '"AP001"').replaceAll("\n", "\r\n"),
    templates.orders +
      "AP001,O2,2025-01-01,2025-01-02,returned,prepaid,0\nAP002,O3,2025-02-20,2025-03-01,kept,cod,10\n",
  );
  assert.equal(pool.excluded, 1);
  assert.deepEqual(pool.people.map((p) => [p.kept, p.full, p.prepaid, cohort(p)]), [[
    1,
    1,
    1,
    "interest",
  ], [1, 0, 0, "interest"]]);
});
test("reject invalid consent, unexpected PII columns, formula cells and duplicate IDs", () => {
  for (
    const text of [
      "A,yes,kit,0,0,0",
      "A,1,kit,0,1,1",
      "=A,1,kit,1,1,1",
      "A,1,kit,1,1,1\nA,0,kit,1,0,0",
      "name@example.com,1,kit,1,1,1",
    ]
  ) {
    assert.throws(() => load(audience(text)));
  }
  assert.throws(() => load(templates.audience.replace("source", "email")));
});
test("reject future knowledge, unmatched customers and repeated orders", () => {
  const row = "AP001,O,2025-01-03,2025-01-30,kept,prepaid,0";
  for (
    const text of [
      row.replace("2025-01-30", form.start),
      row.replace("AP001", "B"),
      row + "\n" + row,
      row.replace("01-03", "02-03"),
    ]
  ) {
    assert.throws(() => load(undefined, orders(text)));
  }
  assert.throws(() => profiles(templates.audience, templates.orders, form.start, "2025-01-10"));
});
test("consented IDs only, balanced per group, capped at worst case and no duplicates", async () => {
  const source = Array.from({ length: 39 }, (_, i) => "C" + i + ",1,store,0,0," + (i % 2)).join(
    "\n",
  );
  const pool = load(audience(source), columns.orders);
  assert.deepEqual(available(pool, make()), [0, 9, 10]);
  for (const focus of ["all", "rest", "interest"]) {
    const plan = await allocate(make({ budget: "759.99", focus }), pool);
    assert.equal(plan.people.length, 8);
    assert.equal(new Set(plan.people.map((p) => p.id)).size, 8);
    plan.people.forEach((p, i) => {
      assert.equal(p.arm, i % 2 ? "coupon" : "full");
      if (focus !== "all") assert.equal(cohort(p), focus);
      if (i % 2) assert.equal(cohort(p), cohort(plan.people[i - 1]));
    });
    assert.ok(assignmentCSV(plan).includes("REHEARSAL_ONLY"));
    assert.equal(assignmentCSV(plan).trim().split("\n").length, 9);
    assert.deepEqual(await restore(JSON.stringify(plan)), plan);
  }
});
test("changed plans and synthetic scenarios cannot resume as original work", async () => {
  const plan = await getPlan();
  plan.config.coupon++;
  await assert.rejects(restore(JSON.stringify(plan)));
  const sample = await allocate(make(), load(), () => .3);
  await assert.rejects(restore(JSON.stringify(sample)));
});
test("reject early or unconfirmed analysis and unfinished templates", async () => {
  const plan = await getPlan(), csv = ledger(plan, () => none);
  assert.throws(() => evaluate(plan, csv, { ...settled, asOf: "2026-02-01" }));
  assert.throws(() => evaluate(plan, csv, { ...settled, settled: false }));
  assert.throws(() => evaluate(plan, blankOutcomes(plan), settled));
  assert.equal(evaluate(plan, csv, settled).rows[0].action, "hold");
});
test("reject missing, unknown, duplicated and cross-plan customer outcomes", async () => {
  const plan = await getPlan(), csv = ledger(plan, () => none);
  for (
    const text of [
      csv.split("\n").slice(0, 2).join("\n"),
      csv.replace("AP001", "AP002"),
      csv.replace("AP001", "ALIEN"),
      csv.replace(plan.id, "WRONG"),
    ]
  ) assert.throws(() => outcomes(plan, text));
});
test("reject wrong-arm discounts, impossible hours, blank costs and pending returns", async () => {
  const plan = await getPlan();
  for (
    const invalid of [
      "kept,0,prepaid,150,40",
      "kept,48,cod,0,10",
      "none,1,cod,0,0",
      "rto,1,cod,0,0",
      "kept,0,prepaid,0,-1",
      "pending,23,cod,0,100",
      "returned,47,prepaid,0,",
      "kept,0,wire,0,100",
    ]
  ) {
    assert.throws(() => outcomes(plan, ledger(plan, () => invalid)));
  }
  assert.throws(() =>
    outcomes(plan, ledger(plan, (p) => p.arm === "full" ? none : "kept,1,cod,125,120"))
  );
});
test("account for nonbuyers, kept, cancellations, RTO, returns and unused coupons to the paise", async () => {
  const plan = await getPlan();
  const cases = [
    [none, -100],
    ["rto,1,cod,150,29.99", -3099],
    ["returned,47,prepaid,150,110", -11100],
    ["cancelled,4,cod,0,0", -100],
    ["kept,1,cod,0,849", 64900],
    ["kept,1,prepaid,150,849", 49900],
  ];
  for (const [input, expected] of cases) {
    const [r] = evaluate(plan, ledger(plan, (p) => p.arm === "full" ? none : input), settled).rows;
    assert.equal(r.coupon.net, expected);
    assert.equal(r.full.net, -100);
    assert.equal(r.diff, expected + 100);
    assert.equal(r.low, null);
  }
});
test("rank ignores treatment arm and future behaviour", async () => {
  const plan = await getPlan();
  const csv = rankingCSV(plan);
  const before = plan.people.slice().sort(priority);
  evaluate(plan, ledger(plan, (p) => p.id === before[0].id ? none : "kept,3,prepaid,0,1"), settled);
  assert.equal(rankingCSV(plan), csv);
  assert.equal(before[0].id, "AP001");
});
async function compare(a, b, cost = "849", changes = {}, extra = null) {
  const pool = load(
    audience(Array.from({ length: 2000 }, (_, i) => "C" + i + ",1,kit,1,1,0").join("\n")),
    columns.orders,
  );
  const plan = await allocate(make(changes), pool);
  const csv = ledger(plan, (p, i) => {
    if (i === 0 && extra) return extra;
    const coupon = p.arm === "coupon";
    return Math.floor(i / 2) < (coupon ? b : a)
      ? "kept,11,prepaid," + (coupon ? 150 : 0) + "," + cost
      : none;
  });
  return evaluate(plan, csv, settled).rows[0];
}
test("sales rise while contribution falls, so keep full price", async () => {
  const r = await compare(800, 820);
  assert.equal(r.action, "full");
  assert.equal(r.diff, -11000);
  assert.ok(r.high < 0);
});
test("strong profitable change allows only a bounded retest", async () => {
  const r = await compare(100, 300);
  assert.equal(r.action, "coupon");
  assert.equal(r.diff, 8500);
  assert.ok(r.low > 1500);
  const se = Math.sqrt((.09 * 65000 ** 2 + .21 * 50000 ** 2) / 999);
  assert.ok(Math.abs(r.low - (8500 - 2.4 * se)) < .0001);
});
test("hold for noise, too few events, no variance, negative economics, missing assumptions and outliers", async () => {
  for (
    const row of [
      await compare(100, 130),
      await compare(10, 300),
      await compare(100, 1000),
      await compare(700, 100, "1800"),
      await compare(100, 300, "849", { target: "", base: "", unit: "" }),
      await compare(100, 300, "849", {}, "rto,1,cod,0,999999"),
    ]
  ) {
    assert.equal(row.action, "hold", row.reason);
  }
});
test("reproducible synthetic example surfaces all three decisions and a failed ranking", async () => {
  const { report } = await example();
  assert.deepEqual(report.rows.map((r) => r.action), ["full", "coupon", "hold"]);
  assert.deepEqual(report.rows.map((r) => r.coupon.net - r.full.net), [-9179000, 9743000, -8000]);
  assert.equal(report.rank.signals.orders, 197);
  assert.equal(report.rank.usual.orders, 282);
  assert.ok(report.demo);
});
