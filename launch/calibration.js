// Deterministic synthetic check of the complete analysis under equal expected
// margins. This is a diagnostic for the code, not a forecast for a specific brand.
import { allocate, config, evaluate } from "./engine.js";
import { columns, profiles } from "./data.js";
let seed = 376913;
const random = () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 2 ** 32);
const c = config({
  sku: "TEST",
  price: "1499",
  unit: "849",
  coupon: "150",
  hurdle: "0",
  contact: "1",
  budget: "150000",
  days: "30",
  start: "2025-06-01",
  base: "10",
  target: "25",
}, "2025-05-31");
const sample = [
  columns.audience,
  ...Array.from({ length: 1200 }, (_, i) => "C" + i + ",1,store,0,0,0"),
].join("\n");
const plan = await allocate(c, profiles(sample, columns.orders, c.start), random);
const counts = { coupon: 0, full: 0, hold: 0 };
// Full price gives ₹650 x 10% = ₹65. The offer gives ₹500 x 13% = ₹65.
// Every assignment pays the same ₹1 contact cost.
for (let run = 0; run < 1000; run++) {
  const csv = [columns.outcomes];
  for (const p of plan.people) {
    const offer = p.arm === "coupon";
    const order = random() < (offer ? .13 : .10);
    csv.push(
      [plan.id, p.id, order ? ("kept,0,prepaid," + (offer ? 150 : 0) + ",849") : "none,,,0,0"].join(
        ",",
      ),
    );
  }
  const result = evaluate(plan, csv.join("\n"), { asOf: "2025-07-05", settled: true });
  counts[result.rows[0].action]++;
}
console.log("One cohort, 1,000 equal-margin simulations", counts);
