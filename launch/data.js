// Single-SKU pilot. CSV fields are deliberately restricted to portable tokens.
// Reject arbitrary text, unknown columns and spreadsheet formulas.
export const columns = {
  audience: "customer_id,opt_in,source,tried,favourite,waitlist",
  orders: "customer_id,order_id,ordered_on,settled_on,status,payment,discount_inr",
  outcomes: "plan_id,customer_id,status,order_hour,payment,discount_inr,variable_cost_inr",
};
export const templates = {
  audience: columns.audience +
    "\nAP001,1,kit,1,1,0\nAP002,1,instagram,0,0,1\nAP003,0,store,0,0,0\n",
  orders: columns.orders + "\nAP001,O001,2025-01-03,2025-01-30,kept,prepaid,0\n",
};
export function check(condition, message) {
  if (!condition) throw Error(message);
}
export function token(value, label) {
  check(
    typeof value === "string" && /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(value),
    label + " requires a short ID using letters, digits, hyphens or underscores.",
  );
  return value;
}
export function paise(value, label) {
  check(
    typeof value === "string" && /^(0|[1-9]\d{0,6})(\.\d{1,2})?$/.test(value),
    label + " must be a nonnegative INR amount with at most two decimals.",
  );
  const [whole, cents = ""] = value.split(".");
  return Number(whole) * 100 + Number(cents.padEnd(2, "0"));
}
export function day(value, label) {
  const stamp = Date.parse(value + "T00:00:00Z");
  check(
    typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value) && Number.isFinite(stamp) &&
      new Date(stamp).toISOString().slice(0, 10) === value,
    label + " requires YYYY-MM-DD.",
  );
  return stamp / 86400000;
}
export function localDate(time = Date.now()) {
  return new Date(time + 19800000).toISOString().slice(0, 10);
}
export function dateAfter(value, offset) {
  return new Date((day(value, "Date") + offset) * 86400000).toISOString().slice(0, 10);
}
function rows(input, type, visit) {
  check(typeof input === "string" && input.length <= 25_000_000, "Use a CSV under 25 MB.");
  const lines = input.replace(/^\uFEFF/, "").trimEnd().split(/\r?\n/);
  const fields = columns[type].split(",");
  for (let i = 0; i < lines.length; i++) {
    const where = type + " line " + (i + 1) + " · ";
    const values = lines[i].split(",").map((raw) => raw.trim().replace(/^"([^"]*)"$/, "$1"));
    if (!i) {
      check(
        values.join(",") === columns[type],
        "Use the exact " + type + " template columns in order. Remove names and contact details.",
      );
      continue;
    }
    check(values.length === fields.length, where + "unexpected number of fields.");
    const record = Object.fromEntries(fields.map((key, j) => [key, values[j]]));
    token(record.customer_id, where + "customer_id");
    visit(record, where);
  }
}
const sources = ["kit", "instagram", "store", "other"];
export const groups = [
  { id: "repeat", name: "Full-price regulars", detail: "At least two full-price orders kept" },
  {
    id: "interest",
    name: "Product interest",
    detail: "Other customers who picked this SKU or joined its waitlist",
  },
  { id: "rest", name: "Other opt-ins", detail: "Remaining customers with permission to contact" },
];
export function cohort(p) {
  return p.full >= 2 ? "repeat" : p.favourite || p.waitlist ? "interest" : "rest";
}
export function validateProfile(p) {
  token(p.id, "Customer");
  check(
    sources.includes(p.source) &&
      [p.tried, p.waitlist, p.favourite].every((v) => typeof v === "boolean") &&
      (!p.favourite || p.tried),
    "Invalid audience signals.",
  );
  check(
    [p.full, p.kept, p.prepaid].every((v) => Number.isSafeInteger(v) && v >= 0 && v <= 1_000_000) &&
      p.kept >= p.full && p.kept >= p.prepaid &&
      (p.kept ? Number.isSafeInteger(p.days) && p.days > 0 : p.days === null),
    "Invalid purchase history.",
  );
}
export function profiles(audience, orders, launch, today = localDate()) {
  const cutoff = day(launch, "Launch date");
  const ids = new Set(), people = new Map(), orderIds = new Set();
  rows(audience, "audience", (a, where) => {
    const id = a.customer_id;
    check(!ids.has(id), where + "duplicate customer.");
    ids.add(id);
    check(
      [a.opt_in, a.tried, a.favourite, a.waitlist].every((v) => ["0", "1"].includes(v)),
      where + "flags must be 0 or 1.",
    );
    check(sources.includes(a.source), where + "source must be kit, instagram, store or other.");
    check(a.favourite === "0" || a.tried === "1", where + "a favourite requires reported use.");
    if (a.opt_in === "1") {
      people.set(id, {
        id,
        source: a.source,
        tried: a.tried === "1",
        favourite: a.favourite === "1",
        waitlist: a.waitlist === "1",
        kept: 0,
        full: 0,
        prepaid: 0,
        days: null,
      });
    }
  });
  check(people.size > 0 && people.size <= 100000, "Provide 1–100,000 opted-in customers.");
  rows(orders, "orders", (o, where) => {
    token(o.order_id, where + "order_id");
    check(!orderIds.has(o.order_id), where + "duplicate order.");
    orderIds.add(o.order_id);
    check(ids.has(o.customer_id), where + "customer missing from the audience file.");
    const placed = day(o.ordered_on, where + "ordered_on"),
      settled = day(o.settled_on, where + "settled_on");
    check(
      placed <= settled && settled < cutoff && o.settled_on <= today,
      where + "use only orders settled before launch and known today.",
    );
    check(
      ["kept", "returned", "cancelled", "rto"].includes(o.status) &&
        ["cod", "prepaid"].includes(o.payment),
      where + "invalid status or payment.",
    );
    const discount = paise(o.discount_inr, where + "discount");
    const p = people.get(o.customer_id);
    if (!p || o.status !== "kept") return;
    p.kept++;
    p.full += Number(discount === 0);
    p.prepaid += Number(o.payment === "prepaid");
    p.days = Math.min(p.days ?? Infinity, cutoff - placed);
  });
  return { people: [...people.values()], excluded: ids.size - people.size };
}
export function outcomes(plan, input) {
  const assigned = new Map(plan.people.map((p) => [p.id, p]));
  const result = new Map();
  rows(input, "outcomes", (r, where) => {
    check(r.plan_id === plan.id, where + "wrong plan ID.");
    const p = assigned.get(r.customer_id);
    check(p && !result.has(p.id), where + "unknown or duplicate assignment.");
    const kept = r.status === "kept", none = r.status === "none";
    check(
      ["kept", "returned", "rto", "cancelled", "none"].includes(r.status),
      where + "use kept, returned, rto, cancelled or none.",
    );
    const discount = paise(r.discount_inr, where + "discount"),
      cost = paise(r.variable_cost_inr, where + "cost");
    check(
      !discount || (p.arm === "coupon" && discount === plan.config.coupon),
      where + "discount outside the agreed offer.",
    );
    if (none) {
      check(
        r.payment === "" && r.order_hour === "" && !discount && !cost,
        where + "non-buyers need blank hour and payment with zero amounts.",
      );
    } else {
      check(
        ["cod", "prepaid"].includes(r.payment) &&
          /^(?:[0-9]|[1-3][0-9]|4[0-7])$/.test(r.order_hour),
        where + "supply cod or prepaid and order hour 0–47.",
      );
      check(
        cost > 0 || r.status === "cancelled",
        where + "enter actual variable cost, including return costs.",
      );
    }
    result.set(p.id, {
      status: r.status,
      kept,
      discount,
      cost,
      prepaid: r.payment === "prepaid",
      hour: none ? null : Number(r.order_hour),
      net: (kept ? plan.config.price - discount : 0) - cost - plan.config.contact,
    });
  });
  check(
    result.size === assigned.size,
    "Missing " + (assigned.size - result.size) +
      " outcomes. Include every assignment, even non-buyers.",
  );
  return result;
}
export function blankOutcomes(plan) {
  return columns.outcomes + "\n" +
    plan.people.map((p) => [plan.id, p.id, "", "", "", "", ""].join(",")).join("\n") + "\n";
}
