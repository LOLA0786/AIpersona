// Deliberately artificial scenarios to exercise win, loss and inconclusive paths.
// Never train on these inputs or allow reimport as brand assignments.
import { allocate, config, evaluate } from "./engine.js";
import { columns, profiles } from "./data.js";

export async function example() {
  let seed = 5881;
  const random = () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 2 ** 32);
  const c = config({
    sku: "AMBER-50",
    price: "1499",
    coupon: "150",
    budget: "600000",
    contact: "1",
    days: "30",
    hurdle: "15",
    unit: "849",
    base: "10",
    target: "25",
    start: "2025-08-01",
  }, "2025-07-31");
  const audience = [columns.audience], orders = [columns.orders];
  for (let i = 0; i < 7200; i++) {
    const id = "C" + (10001 + i), repeat = i < 2400, interest = i >= 2400 && i < 4800;
    const tried = +(random() < .62), favourite = +(tried && (interest || repeat && random() < .24));
    const waitlist = +(interest && (!favourite || random() < .52) || repeat && random() < .17);
    audience.push(
      [id, 1, tried ? "kit" : waitlist ? "instagram" : "store", tried, favourite, waitlist].join(
        ",",
      ),
    );
    const n = repeat ? 2 + Math.floor(random() * 4) : Math.floor(random() * 2);
    for (let j = 1; j <= n; j++) {
      orders.push(
        [
          id,
          id + "-" + j,
          "2025-0" + j + "-06",
          "2025-0" + (j + 1) + "-07",
          "kept",
          random() < .7 ? "prepaid" : "cod",
          repeat || random() < .4 ? 0 : 100,
        ].join(","),
      );
    }
  }
  const plan = await allocate(
    c,
    profiles(audience.join("\n"), orders.join("\n"), c.start, "2025-07-31"),
    random,
  );
  const csv = [columns.outcomes];
  for (const p of plan.people) {
    const offer = p.arm === "coupon";
    const chance = p.full >= 2
      ? (offer ? .54 : .52)
      : p.favourite || p.waitlist
      ? (offer ? .38 : .18)
      : (offer ? .085 : .06);
    const r = random();
    const status = r < chance
      ? "kept"
      : r < chance + .02
      ? "rto"
      : r < chance + .04
      ? "returned"
      : "none";
    csv.push(
      [
        plan.id,
        p.id,
        status,
        ...(status === "none" ? ["", "", 0, 0] : [
          Math.floor(random() * 48),
          status === "rto" || random() < .24 ? "cod" : "prepaid",
          offer ? 150 : 0,
          status === "kept" ? 849 : 110,
        ]),
      ].join(","),
    );
  }
  return { plan, report: evaluate(plan, csv.join("\n"), { asOf: "2025-09-02", settled: true }) };
}
