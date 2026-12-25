import React, { useMemo, useState } from "react";
import { cohort, groups } from "./data.js";
import { rankingCSV, reasons, shortlist } from "./engine.js";
export const count = (n) => n.toLocaleString("en-IN");
export const money = (v, dp = 2) =>
  (v < 0 ? "−" : "") + "₹" +
  (Math.abs(v) / 100).toLocaleString("en-IN", { maximumFractionDigits: dp });
const diff = (v) => (v > 0 ? "+" : "") + money(v);
const pct = (k, n) => (100 * k / n).toFixed(1) + "%";
export function download(name, text) {
  const url = URL.createObjectURL(
    new Blob([text], {
      type: name.endsWith(".json") ? "application/json" : "text/csv;charset=utf-8",
    }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
const actions = { full: "Keep full price", coupon: "Retest coupon", hold: "Hold decision" };
function Forest({ report }) {
  const { rows, config: c } = report;
  const limit = Math.max(
    1000,
    ...rows.flatMap((r) => [Math.abs(r.diff), Math.abs(r.low), Math.abs(r.high)]),
  );
  const span = Math.ceil(limit / 1000) * 1000;
  const at = (x) => (50 + 46 * x / span) + "%";
  return (
    <section className="paper">
      <div className="section-title">
        <div>
          <h2>What did the coupon earn?</h2>
          <p>Incremental contribution per assigned customer, including non-buyers.</p>
        </div>
        <div className="legend">
          <i /> Approx. 95% simultaneous range
        </div>
      </div>
      <div className="forest axis">
        <span>Audience</span>
        <div className="ticks">
          <span>{money(-span)}</span>
          <span>₹0</span>
          <span>+{money(span)}</span>
        </div>
        <span>Difference</span>
        <span>Next step</span>
      </div>
      {rows.map((r) => (
        <div className={"forest " + r.action} key={r.id}>
          <div>
            <strong>{r.name}</strong>
            <small>{count(r.full.n)} per arm</small>
          </div>
          <div className="plot" aria-hidden="true">
            {r.low !== null && <i style={{ left: at(r.low), right: at(-r.high) }} />}
            <b style={{ left: at(r.diff) }} />
          </div>
          <div>
            <strong className="estimate">{diff(r.diff)}</strong>
            <small>
              {r.low === null ? "Range withheld" : money(r.low) + " to " + money(r.high)}
            </small>
          </div>
          <div>
            <span className="tag">{actions[r.action]}</span>
          </div>
        </div>
      ))}
      <p className="foot">
        The coupon needs to earn over <b>{money(c.hurdle)}</b>{" "}
        extra per person at the low end of the range to qualify for another capped test.
      </p>
    </section>
  );
}
function Ledger({ report }) {
  return (
    <section className="paper">
      <h2>Follow the money</h2>
      <p>
        Each row includes the full assigned audience. Net contribution subtracts discounts, variable
        costs and contact costs.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Audience",
                "Arm",
                "Placed",
                "Kept",
                "Kept prepaid",
                "RTO + returns",
                "Discounts¹",
                "Costs²",
                "Net total",
                "Net / person",
              ].map((s) => <th key={s}>{s}</th>)}
            </tr>
          </thead>
          <tbody>
            {report.rows.flatMap((r) =>
              ["full", "coupon"].map((arm) => {
                const a = r[arm];
                return (
                  <tr key={r.id + arm}>
                    <td>{r.name}</td>
                    <td>{arm === "full" ? "Full price" : "Coupon"}</td>
                    <td>{count(a.placed)}</td>
                    <td>
                      {count(a.kept)} <small>{pct(a.kept, a.n)}</small>
                    </td>
                    <td>{count(a.prepaid)}</td>
                    <td>{count(a.failed)}</td>
                    <td>{money(a.discounts)}</td>
                    <td>{money(a.cost + a.n * report.config.contact)}</td>
                    <td>{money(a.net)}</td>
                    <td>
                      <b>{money(a.mean)}</b>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
      <small>
        ¹ Redeemed on kept orders. ² Includes the same contact cost for every assignment, with
        unsold stock recovery reflected in return costs. RTO means returned to origin.
      </small>
    </section>
  );
}
function Benchmark({ rank }) {
  const delta = rank.signals.orders - rank.usual.orders;
  return (
    <section className="paper">
      <div className="over">Shortlist check · full-price arm only</div>
      <h2>Which shortlist found more prepaid buyers?</h2>
      <p>
        Each rule chose {count(rank.k)}{" "}
        customers from the same arm before counting prepaid purchases kept after returns.
      </p>
      {(!rank.observedHistory || !rank.directSignals) && (
        <p className="warning">
          Insufficient history or direct signals to compare these rules. A ranking may reduce to an
          ID tie-break.
        </p>
      )}
      <div className="bench">
        {[["signals", "Preferences + purchase signals"], ["usual", "Order count + recency"]].map((
          [key, label],
        ) => (
          <div key={key}>
            <b>{label}</b>
            <span>
              <strong>{count(rank[key].orders)}</strong> in 48h · {count(rank[key].early)} in 12h
            </span>
          </div>
        ))}
      </div>
      <p className="foot">
        {rank.observedHistory && rank.directSignals && (
          <>
            <b>
              {delta < 0
                ? "Purchase history won by " + (-delta) + "."
                : delta > 0
                ? "The combined rule led by " + delta + "."
                : "The rules tied."}
            </b>{" "}
            {delta <= 0
              ? "Keep the simpler rule."
              : "Check the result on another launch before switching."}
            {" "}
          </>
        )}The shortlists share {count(rank.overlap)}{" "}
        customers. This comparison cannot establish an effect of outreach.
      </p>
    </section>
  );
}
export function Report({ report, openAudience }) {
  const { config: c, rows } = report;
  const best = rows.filter((r) => r.action === "coupon");
  const headline = best.length === 1
    ? "Retest the coupon in one group."
    : best.length
    ? "Retest the coupon in " + best.length + " groups."
    : "Keep the coupon on hold.";
  return (
    <>
      <section className="headline">
        <div>
          <div className="over">
            {c.sku} &nbsp; / &nbsp; {c.start} &nbsp; / &nbsp; 48-hour launch
          </div>
          <h1>{headline}</h1>
          <p>
            {best.length
              ? "Cleared the profit hurdle — " + best.map((r) => r.name).join(", ") + "."
              : "No audience cleared the evidence and profit checks."} {report.demo
              ? "These figures illustrate the method with invented orders."
              : "Check delivery and exposure logs before acting."}
          </p>
        </div>
        <div className="stats">
          <div>
            <small>Assigned</small>
            <b>{count(report.assigned)}</b>
          </div>
          <div>
            <small>List price</small>
            <b>{money(c.price)}</b>
          </div>
          <div>
            <small>Coupon</small>
            <b>{money(c.coupon)}</b>
          </div>
        </div>
      </section>
      <Forest report={report} />
      <div className="insights">
        {rows.map((r) => (
          <article key={r.id} className={r.action}>
            <div className="over">{r.name}</div>
            <h3>
              {r.coupon.kept - r.full.kept > 0 ? "+" : ""}
              {r.coupon.kept - r.full.kept} kept orders <span>·</span>{" "}
              {diff(r.coupon.net - r.full.net)}
            </h3>
            <p>{r.reason}</p>
            <small>{r.detail}</small>
          </article>
        ))}
      </div>
      <Ledger report={report} />
      <Benchmark rank={report.rank} />
      <details className="paper">
        <summary>How to read the evidence</summary>
        <p>
          Randomise one identical message with or without one coupon. Each kept single-unit order
          earns list price less its actual discount. Deduct variable costs on every order, even
          failed deliveries, and {money(c.contact)}{" "}
          per assignment. This measures the offer alone. It cannot tell you whether sending a
          message beats silence.
        </p>
        <p>
          Each range uses the difference between average contributions ± 2.4 unpooled standard
          errors. This is a large-sample approximation with a Bonferroni correction for three
          prespecified groups. Read once after settlement. Hold with fewer than 100 assignments or
          20 kept orders per arm, no variation or a single customer accounting for over 10% of
          variation in an arm.
        </p>
        <p>
          Confirm equal delivery, no competing promotions, no shared coupons and complete return
          costs. If these checks fail, discard the recommendation. Neither fee recovery nor
          long-term repeat sales are measured here.
        </p>
        <small>
          Plan {report.id} · Read {report.asOf} ·{" "}
          {report.demo ? "Synthetic illustration" : "Customer file"}
        </small>
      </details>
      <div className="tools">
        <button onClick={openAudience}>Inspect shortlist</button>
        <button
          onClick={() => download(report.id + "-report.json", JSON.stringify(report, null, 2))}
        >
          Export report ↓
        </button>
        <button onClick={() => window.print()}>Print report</button>
      </div>
    </>
  );
}
export function Audience({ plan }) {
  const [query, setQuery] = useState("");
  const ordered = useMemo(() => shortlist(plan).map((p, i) => ({ ...p, rank: i + 1 })), [plan]);
  const matches = ordered.filter((p) => p.id.toLowerCase().includes(query.trim().toLowerCase()));
  return (
    <section className="paper">
      <div className="section-title">
        <h2>Early buyer shortlist</h2>
        <button onClick={() => download(plan.id + "-ranks.csv", rankingCSV(plan))}>
          Export ranks ↓
        </button>
      </div>
      <p>
        The fixed rule sorts by the number of direct signals (favourite and waitlist), then
        full-price purchases, prepaid purchases, orders and recency. These are hypotheses, without
        individual probabilities. Keep the random test arms unchanged.
      </p>
      <div className="section-title">
        <input
          type="search"
          aria-label="Search customer ID"
          placeholder="Search customer ID"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <small>Showing {Math.min(matches.length, 50)} of {count(matches.length)} · {plan.id}</small>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {["Rank", "Customer", "Source", "Prior signals", "Group", "Test arm"].map((t) => (
                <th key={t}>{t}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {matches.slice(0, 50).map((p) => (
              <tr key={p.id}>
                <td>{count(p.rank)}</td>
                <td>
                  <b>{p.id}</b>
                </td>
                <td>{p.source}</td>
                <td>{reasons(p)}</td>
                <td>{groups.find((g) => g.id === cohort(p)).name}</td>
                <td>{p.arm === "full" ? "Full price" : "Coupon"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <small>
        Use opaque IDs. Check opt-outs in your own system before sending anything. The export
        includes all assigned customers.
      </small>
    </section>
  );
}
