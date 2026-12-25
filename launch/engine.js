import {
  check,
  cohort,
  dateAfter,
  day,
  groups,
  localDate,
  outcomes,
  paise,
  token,
  validateProfile,
} from "./data.js";

function validateConfig(c) {
  token(c.sku, "SKU");
  day(c.start, "Launch");
  check(c.focus === "all" || groups.some((g) => g.id === c.focus), "Choose a valid audience.");
  if (c.assumptions) {
    const { unit, base, target } = c.assumptions;
    check(Number.isInteger(unit) && unit > 0 && unit < 1e9, "Enter a positive per-order cost.");
    check(
      [base, target].every((x) => Number.isInteger(x) && x > 0 && x < 10000),
      "Use rates between 0.01% and 99.99%.",
    );
  }
  check(
    [c.price, c.coupon, c.contact, c.budget, c.hurdle].every((v) =>
      Number.isSafeInteger(v) && v >= 0 && v < 1e9
    ),
    "Check the money fields.",
  );
  check(c.price > c.coupon && c.coupon > 0, "Offer a positive coupon below list price.");
  check(
    Number.isInteger(c.days) && c.days >= 1 && c.days <= 365,
    "Use a settlement delay of 1–365 days.",
  );
  check(c.budget >= c.coupon + 2 * c.contact, "The budget must cover at least one pair.");
}
export function config(form, today = localDate()) {
  const assumptions = form.unit || form.base || form.target
    ? {
      unit: paise(form.unit, "Unit cost"),
      base: paise(form.base, "Full-price rate"),
      target: paise(form.target, "Offer rate"),
    }
    : null;
  const c = {
    focus: form.focus ?? "all",
    assumptions,
    sku: form.sku,
    start: form.start,
    days: Number(form.days),
    price: paise(form.price, "Price"),
    coupon: paise(form.coupon, "Coupon"),
    contact: paise(form.contact, "Cost per contact"),
    budget: paise(form.budget, "Spend cap"),
    hurdle: paise(form.hurdle, "Profit hurdle"),
  };
  validateConfig(c);
  check(
    c.start > today,
    "Choose a future launch date in India. Record the plan before first contact.",
  );
  return c;
}
export const readOn = (c) => dateAfter(c.start, c.days + 2);
export const pairCost = (c) => c.coupon + 2 * c.contact;
export const maxPairs = (c) => Math.floor(c.budget / pairCost(c));

// Rough design check under stated fixed margins and binary kept-order assumptions.
// 2.4 for the simultaneous ranges plus z(.80) for a one-direction planning alternative.
export function design(c) {
  if (!c.assumptions) {
    return { needed: Infinity, warning: "No planning assumptions supplied. Rehearse only." };
  }
  const { base, target, unit } = c.assumptions;
  const a = base / 10000, b = target / 10000;
  const full = c.price - unit, offer = full - c.coupon;
  if (offer <= 0) {
    return { needed: Infinity, warning: "Stop. Even a kept coupon order has no margin." };
  }
  const threshold = (a * full + c.hurdle) / offer;
  const gain = (b - a) * full - b * c.coupon;
  if (gain - c.hurdle < 1e-7 || b * offer <= c.contact) {
    return {
      threshold,
      gain,
      needed: Infinity,
      warning: "Stop. The assumed response misses the hurdle or fails to pay for contact.",
    };
  }
  const variance = a * (1 - a) * full ** 2 + b * (1 - b) * offer ** 2;
  const needed = Math.max(
    100,
    Math.ceil(20 / Math.min(a, b)),
    Math.ceil((2.4 + .842) ** 2 * variance / (gain - c.hurdle) ** 2),
  );
  return { threshold, gain, needed };
}
export function available(pool, c) {
  return groups.map((g) =>
    c.focus === "all" || c.focus === g.id
      ? Math.floor(pool.people.filter((p) => cohort(p) === g.id).length / 2)
      : 0
  );
}
function shuffle(items, random) {
  for (let i = items.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [items[i], items[j]] = [items[j], items[i]];
  }
  return items;
}
// Use fresh randomness for live allocations. No caller-selected seed for a real plan.
function randomSource() {
  const words = new Uint32Array(2048);
  let i = words.length;
  return () => {
    if (i === words.length) {
      crypto.getRandomValues(words);
      i = 0;
    }
    return words[i++] / 2 ** 32;
  };
}
async function fingerprint(body) {
  const bytes = new TextEncoder().encode(JSON.stringify(body));
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, "0")).join("");
}
export async function allocate(c, pool, demoRandom = null) {
  validateConfig(c);
  const rand = demoRandom ?? randomSource();
  const pairs = [];
  for (const g of groups) {
    if (c.focus !== "all" && c.focus !== g.id) continue;
    const members = shuffle(pool.people.filter((p) => cohort(p) === g.id), rand);
    for (let i = 1; i < members.length; i += 2) pairs.push([members[i - 1], members[i]]);
  }
  check(pairs.length, "No cohort has two eligible contacts. Add more opt-ins.");
  // Sampling complete pairs preserves balance even under a tight budget.
  const people = shuffle(pairs, rand).slice(0, maxPairs(c)).flatMap((
    [a, b],
  ) => [{ ...a, arm: "full" }, { ...b, arm: "coupon" }]);
  const body = {
    version: 1,
    demo: !!demoRandom,
    config: c,
    eligible: pool.people.length,
    excluded: pool.excluded,
    people,
  };
  const digest = await fingerprint(body);
  return { ...body, id: (body.demo ? "DEMO-" : "AP-") + digest.slice(0, 16), digest };
}
export async function restore(text) {
  const { id, digest, ...body } = JSON.parse(text);
  check(
    body.version === 1 && body.demo === false && typeof digest === "string" &&
      digest === await fingerprint(body) &&
      id === "AP-" + digest.slice(0, 16),
    "Use the original pilot JSON. The plan changed or is a sample.",
  );
  validateConfig(body.config);
  const seen = new Set();
  check(
    Array.isArray(body.people) && body.people.length >= 2 && body.people.length % 2 === 0 &&
      body.people.length <= Math.min(body.eligible, 100000, 2 * maxPairs(body.config)),
    "Invalid allocation size.",
  );
  body.people.forEach((p, i) => {
    validateProfile(p);
    check(
      body.config.focus === "all" || cohort(p) === body.config.focus,
      "Customer outside the selected group.",
    );
    check(
      !seen.has(p.id) && p.arm === (i % 2 ? "coupon" : "full") &&
        (!i || i % 2 === 0 || cohort(p) === cohort(body.people[i - 1])),
      "Duplicate customer or unbalanced assignment.",
    );
    seen.add(p.id);
  });
  return { ...body, id, digest };
}

const byId = (a, b) => a.id < b.id ? -1 : a.id === b.id ? 0 : 1;
function baseline(a, b) {
  return b.kept - a.kept || (a.days ?? Infinity) - (b.days ?? Infinity) || byId(a, b);
}
// A fixed, testable shortlist rule. Never consumes outcomes or a random persona.
export function priority(a, b) {
  return Number(b.favourite) + Number(b.waitlist) - Number(a.favourite) - Number(a.waitlist) ||
    b.full - a.full || b.prepaid - a.prepaid || baseline(a, b);
}
export function reasons(p) {
  return [
    p.favourite ? "Picked this SKU" : p.tried ? "Tried sample" : null,
    p.waitlist ? "Waitlisted" : null,
    p.full ? p.full + " full-price" : null,
    p.prepaid ? p.prepaid + " prepaid" : null,
  ].filter(Boolean).join(" · ") || "Opt-in only";
}
export function shortlist(plan) {
  return plan.people.slice().sort(priority);
}
export function rankingCSV(plan) {
  return "plan_id,rank,customer_id,source,cohort,tried,favourite,waitlist,kept,full_price,prepaid,days_since_order\n" +
    shortlist(plan).map((p, i) =>
      [
        plan.id,
        i + 1,
        p.id,
        p.source,
        cohort(p),
        +p.tried,
        +p.favourite,
        +p.waitlist,
        p.kept,
        p.full,
        p.prepaid,
        p.days ?? "",
      ].join(",")
    ).join("\n") + "\n";
}
function rankCheck(plan, records) {
  const full = plan.people.filter((p) => p.arm === "full");
  const k = Math.max(1, Math.floor(full.length / 5));
  function tally(compare) {
    const selected = full.slice().sort(compare).slice(0, k);
    const buyers = selected.map((p) => records.get(p.id)).filter((r) => r.kept && r.prepaid);
    return { orders: buyers.length, early: buyers.filter((r) => r.hour < 12).length };
  }
  return {
    k,
    signals: tally(priority),
    usual: tally(baseline),
    observedHistory: full.some((p) => p.kept > 0),
    directSignals: full.some((p) => p.waitlist || p.favourite),
    overlap: (() => {
      const ids = new Set(full.slice().sort(priority).slice(0, k).map((p) => p.id));
      return full.slice().sort(baseline).slice(0, k).filter((p) => ids.has(p.id)).length;
    })(),
  };
}
function totals(values) {
  const n = values.length;
  const sum = (fn) => values.reduce((s, v) => s + fn(v), 0);
  const net = sum((v) => v.net), mean = net / n;
  const squares = sum((v) => (v.net - mean) ** 2);
  const dominated = values.some((v) => (v.net - mean) ** 2 > squares * .1);
  return {
    n,
    net,
    mean,
    kept: sum((v) => +v.kept),
    prepaid: sum((v) => +(v.kept && v.prepaid)),
    placed: sum((v) => +(v.status !== "none")),
    discounts: sum((v) => v.kept ? v.discount : 0),
    failed: sum((v) => +(v.status === "rto" || v.status === "returned")),
    cost: sum((v) => v.cost),
    variance: n < 2 ? 0 : squares / (n - 1),
    dominated,
  };
}
function contrast(g, members, results, c) {
  const arm = (name) => totals(members.filter((p) => p.arm === name).map((p) => results.get(p.id)));
  const full = arm("full"), coupon = arm("coupon");
  const diff = coupon.mean - full.mean;
  const se = Math.sqrt(full.variance / full.n + coupon.variance / coupon.n);
  // Large-sample, unpooled SE. 2.4 rounds up z(1 - .05 / (2 * 3)).
  // All three comparisons are fixed before randomisation. Never select a slice after seeing results.
  let issue = "";
  if (full.n < 100) issue = "Fewer than 100 assignments per arm.";
  else if (full.n < design(c).needed) {
    issue = "Rehearsal only. The pre-launch design check did not pass.";
  } else if (Math.min(full.kept, coupon.kept) < 20) issue = "Fewer than 20 kept orders in an arm.";
  else if (!coupon.discounts) {
    issue = "No discount on any kept order. Check delivery and redemption.";
  } else if (!full.variance || !coupon.variance) issue = "An arm has no variation.";
  else if (full.dominated || coupon.dominated) {
    issue = "One customer dominates the variation. Check costs.";
  }
  const low = issue ? null : diff - 2.4 * se, high = issue ? null : diff + 2.4 * se;
  let action = "hold", reason = issue;
  if (!issue) {
    if (low > c.hurdle && coupon.mean > 0) {
      action = "coupon";
      reason = "The lower estimate clears the required gain. Repeat on a capped audience.";
    } else if (high < 0 && full.mean > 0) {
      action = "full";
      reason = "Even the upper estimate favours full price. Skip this coupon.";
    } else if (Math.max(coupon.mean, full.mean) <= 0) {
      reason = "Both arms lost money or broke even. Review unit costs before repeating.";
    } else {
      reason = "The range still allows a loss or too little gain. Keep the current policy.";
    }
  }
  return { ...g, full, coupon, diff, low, high, action, reason };
}
export function evaluate(plan, csv, { asOf = localDate(), settled = false } = {}) {
  check(
    settled && day(asOf, "Read date") >= day(readOn(plan.config), "Settlement"),
    "Wait for settlement and confirm final outcomes.",
  );
  const results = outcomes(plan, csv);
  const rows = groups.flatMap((g) => {
    const members = plan.people.filter((p) => cohort(p) === g.id);
    return members.length ? [contrast(g, members, results, plan.config)] : [];
  });
  return {
    id: plan.id,
    demo: plan.demo,
    asOf,
    config: plan.config,
    units: "INR paise",
    assigned: results.size,
    method:
      "Fixed 48h / assignment. Approximate simultaneous 95% ranges across three cohorts. Coupon minus full.",
    rows,
    rank: rankCheck(plan, results),
  };
}
export function assignmentCSV(plan) {
  const counts = new Map(
    groups.map((g) => [g.id, plan.people.filter((p) => cohort(p) === g.id).length / 2]),
  );
  const required = design(plan.config).needed;
  return "plan_id,customer_id,sku,cohort,arm,coupon_inr,mode\n" +
    plan.people.map((p) =>
      [
        plan.id,
        p.id,
        plan.config.sku,
        cohort(p),
        p.arm,
        p.arm === "coupon" ? plan.config.coupon / 100 : 0,
        plan.demo || counts.get(cohort(p)) < required ? "REHEARSAL_ONLY" : "PILOT",
      ].join(",")
    ).join("\n") + "\n";
}
