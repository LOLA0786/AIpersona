import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  blankOutcomes,
  check,
  cohort,
  dateAfter,
  groups,
  localDate,
  profiles,
  templates,
} from "./data.js";
import {
  allocate,
  assignmentCSV,
  available,
  config,
  design,
  evaluate,
  maxPairs,
  pairCost,
  readOn,
  restore,
} from "./engine.js";
import { Audience, count, download, money, Report } from "./Report.jsx";
import { example } from "./example.js";
import "./pilot.css";

const json = (plan) => download(plan.id + "-plan.json", JSON.stringify(plan));
async function read(file) {
  check(file, "Choose a file.");
  check(file.size <= 40000000, "Use files of 40 MB or less.");
  return file.text();
}
function CSV({ type, label, change, optional = false }) {
  return (
    <label>
      {label}
      <input
        type="file"
        accept=".csv,text/csv"
        required={!optional}
        onChange={(e) => change(e.target.files[0])}
      />
      {templates[type] && (
        <button
          className="link"
          type="button"
          onClick={(e) => {
            e.preventDefault();
            download(type + ".csv", templates[type]);
          }}
        >
          Download {type} template ↓
        </button>
      )}
    </label>
  );
}
function Economics({ c }) {
  const d = design(c);
  return (
    <div className="economics">
      {d.threshold != null && (
        <p>
          To clear the hurdle, the coupon needs a kept order rate above{" "}
          <b>{(d.threshold * 100).toFixed(2)}%</b>. Assumed gain <b>{money(d.gain)}</b> per person.
        </p>
      )}
      {d.warning
        ? (
          <p>
            <b>{d.warning}</b>
          </p>
        )
        : (
          <p>
            Plan for <b>{d.needed > 50000 ? "over 50,000" : count(d.needed)} pairs per group</b>
            {" "}
            {d.needed <= 50000 && (
              <>
                with up to <b>{money(d.needed * pairCost(c))}</b>{" "}
                in coupon and contact exposure each
              </>
            )}. {maxPairs(c) < d.needed && <b>The cap is too low. Rehearse only.</b>}
          </p>
        )}
      <small>
        Planning scenario only. Assumes every coupon buyer redeems, fixed costs per kept order and
        zero costs for failed deliveries. Roughly 80% target power under those assumptions. Real
        losses and cost variation may require more data.
      </small>
    </div>
  );
}
function Start({ go }) {
  const [form, setForm] = useState({
    unit: "",
    base: "",
    target: "",
    focus: "all",
    sku: "",
    start: dateAfter(localDate(), 1),
    days: "30",
    price: "1499",
    coupon: "150",
    budget: "30000",
    hurdle: "15",
    contact: "1",
  });
  const [audience, setAudience] = useState(), [orders, setOrders] = useState();
  const [busy, setBusy] = useState(false), [error, setError] = useState("");
  const [review, setReview] = useState(null);
  function field(name, title, type = "text") {
    return (
      <label>
        {title}
        <input
          required={!(["unit", "base", "target"].includes(name))}
          type={type}
          value={form[name]}
          onChange={(e) => setForm({ ...form, [name]: e.target.value })}
        />
      </label>
    );
  }
  let preview;
  try {
    preview = config(form);
  } catch { /* Show errors on review. */ }
  async function prepare(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const c = config(form);
      const pool = profiles(
        await read(audience),
        orders ? await read(orders) : templates.orders.split("\n")[0],
        c.start,
      );
      const pairs = available(pool, c);
      const size = Math.min(pairs.reduce((a, b) => a + b), maxPairs(c));
      check(size >= 1, "No audience has a pair of eligible customers.");
      setReview({ pool, c, pairs, size });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  async function lock() {
    setBusy(true);
    setError("");
    try {
      const plan = await allocate(review.c, review.pool);
      go(plan);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  const tiny = review && Math.min(review.size, Math.max(...review.pairs)) < design(review.c).needed;
  return (
    <form
      onSubmit={prepare}
      onChange={() => {
        setReview(null);
        setError("");
      }}
    >
      <fieldset disabled={busy}>
        <section className="paper">
          <div className="over">01 / One product · India</div>
          <h2>Can a coupon pay for itself?</h2>
          <p>
            Plan one 48-hour launch starting at midnight IST. Send the same message to both groups.
            Only the offer changes. Prices and costs are in INR.
          </p>
          <div className="fields">
            {field("sku", "Product code / SKU")}
            {field("start", "Launch date", "date")}
            {field("price", "Net list price (₹)")}
            {field("coupon", "Coupon value (₹)")}
            {field("contact", "Cost per contact (₹)")}
            {field("budget", "Coupon + contact cap (₹)")}
            {field("hurdle", "Minimum extra ₹ per person")}
            {field("days", "Days to settle after close")}
          </div>
          <label>
            Audience to test<select
              value={form.focus}
              onChange={(e) => setForm({ ...form, focus: e.target.value })}
            >
              <option value="all">All three groups</option>
              {groups.map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
            </select>
          </label>
          <p>
            For a limited budget, choose one group. Use a past comparable launch for the baseline
            and a realistic coupon scenario. Leave all three assumptions blank to rehearse.
          </p>
          <div className="fields">
            {field("unit", "Expected variable cost per kept order (₹)")}
            {field("base", "Full-price kept order rate (%)")}
            {field("target", "Assumed coupon kept order rate (%)")}
          </div>
          {preview && <Economics c={preview} />}
          {preview && (
            <p className="foot">
              Up to <b>{count(maxPairs(preview) * 2)} people</b>{" "}
              at full redemption. Includes two contacts and one coupon per pair. Fulfilment and
              returns are outside this cap. Earliest read <b>{readOn(preview)}</b>.
            </p>
          )}
        </section>
        <section className="paper">
          <div className="over">02 / Data before launch</div>
          <h2>Bring your opt-ins</h2>
          <p>
            One row per customer. Only use opaque IDs. Keep names, handles, addresses and phone
            numbers out of these files. Clear example rows from the templates.
          </p>
          <div className="fields files">
            <CSV type="audience" label="Audience CSV" change={setAudience} />
            <CSV type="orders" label="Settled orders CSV · optional" change={setOrders} optional />
          </div>
          <details>
            <summary>Column guide and exclusions</summary>
            <p>
              <b>Audience.</b>{" "}
              Set opt_in, tried, favourite and waitlist to 1 for yes, 0 for no. Use reported sample
              use and favourite for this SKU only. A favourite requires tried. Source must be kit,
              instagram, store or other. Use instagram for followers who signed up. Only opt-ins
              enter the plan.
            </p>
            <p>
              <b>Orders.</b>{" "}
              One row per historical order, with unique order_id. Use matching customer_id, dates in
              YYYY-MM-DD, status kept, returned, rto or cancelled, payment prepaid or cod, and
              discount_inr as a number. Only kept purchases count. Include settled orders known
              today, before launch.
            </p>
            <p>
              Each file requires the exact header shown. Use plain UTF-8 CSV and no thousands
              separators. A customer can join once. Use a single contact per household and exclude
              anyone already promised a discount.
            </p>
          </details>
          <label className="check">
            <input type="checkbox" required />I checked consent, removed direct identifiers and used
            only pre-launch signals.
          </label>
          <button className="primary">Review audience →</button>
        </section>
      </fieldset>
      {review && (
        <section className="paper review">
          <div className="over">03 / Review before randomisation</div>
          <h2>
            {count(2 * review.size)} assignments · {money(review.size * pairCost(review.c))}{" "}
            maximum offer spend
          </h2>
          <p>
            {count(review.pool.people.length)} opted in · {count(review.pool.excluded)} opted out ·
            {" "}
            {count(review.pool.people.length - 2 * review.size)}{" "}
            outside the selection, budget or matched pairs.
          </p>
          {groups.map((g, i) => (
            <p key={g.id}>
              <b>{g.name}</b> · {count(review.pairs[i])} available pairs. {g.detail}.
            </p>
          ))}
          <p className="foot">
            {tiny
              ? "Do not spend. No group can meet the design check. Use this to rehearse the file process. "
              : ""}A group needs at least 100 people and 20 kept orders in each arm to report a
            range. At 5% conversion, even 400 people per arm yield only 20 kept orders on average.
            Plan for adequate power before spending.
          </p>
          <button type="button" className="primary" disabled={busy} onClick={lock}>
            {tiny ? "Create rehearsal plan" : "Randomise and freeze plan"} →
          </button>
        </section>
      )}
      {error && <p role="alert">{error}</p>}
    </form>
  );
}

function Readout({ plan, go, finish }) {
  const [file, setFile] = useState(),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const pending = plan && localDate() < readOn(plan.config);
  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const raw = await read(file);
      if (!plan) go(await restore(raw));
      else finish(evaluate(plan, raw, { settled: true }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={submit}>
      {!plan
        ? (
          <section className="paper">
            <div className="over">Resume pilot</div>
            <h2>Open the original plan</h2>
            <p>
              Load the JSON you saved before launch. The original groups, terms and settlement date
              stay fixed.
            </p>
            <label>
              Plan JSON<input
                required
                type="file"
                accept=".json"
                onChange={(e) => setFile(e.target.files[0])}
              />
            </label>
            <button className="primary" disabled={busy}>Open plan →</button>
          </section>
        )
        : (
          <>
            <section className="paper">
              <div className="over">Frozen plan · {plan.id}</div>
              <h2>{plan.config.sku} · {count(plan.people.length)} assigned</h2>
              <p>
                Launch {plan.config.start} at 00:00 IST. Run for 48 hours. Full price{" "}
                {money(plan.config.price)} vs {money(plan.config.coupon)}{" "}
                off. Maximum offer and message exposure{" "}
                {money(plan.people.length / 2 * pairCost(plan.config))}.
              </p>
              <Economics c={plan.config} />
              <div className="tools">
                <button type="button" className="primary" onClick={() => json(plan)}>
                  Save plan JSON ↓
                </button>
                <button
                  type="button"
                  onClick={() => download(plan.id + "-assignment.csv", assignmentCSV(plan))}
                >
                  Assignments CSV ↓
                </button>
                <button
                  type="button"
                  onClick={() => download(plan.id + "-outcomes.csv", blankOutcomes(plan))}
                >
                  Outcomes template ↓
                </button>
              </div>
              <p className="foot">
                <b>Save all three files now.</b>{" "}
                Refresh clears this tab. Keep the original plan with a dated record. Check opt-outs
                again before sending. Use one non-transferable coupon per assigned customer in the
                coupon arm. Never send rows marked REHEARSAL_ONLY. This app sends no messages.
              </p>
              {groups.map((g) => {
                const size = plan.people.filter((p) => cohort(p) === g.id).length / 2;
                return size
                  ? (
                    <p key={g.id}>
                      <b>{g.name}</b> · {count(size)} per arm{" "}
                      {size < design(plan.config).needed ? "· do not spend, rehearsal only" : ""}
                    </p>
                  )
                  : null;
              })}
            </section>
            <section className="paper">
              <div className="over">Final results</div>
              <h2>
                {pending ? "Wait until " + readOn(plan.config) : "Reconcile every assignment"}
              </h2>
              <p>
                Use the first qualifying single-unit order in the 48 hours. For each assignment fill
                the outcomes template, including customers who bought nothing.
              </p>
              <details>
                <summary>How to classify orders and costs</summary>
                <p>
                  <b>status</b>{" "}
                  is kept, returned, rto, cancelled or none. For none, leave order_hour and payment
                  empty and enter 0 for both amounts. For orders, use the elapsed whole hour from
                  launch (0–47), payment prepaid or cod and actual discount in INR (0 or the
                  assigned coupon). A kept order must be paid and past returns.
                </p>
                <p>
                  <b>variable_cost_inr</b>{" "}
                  includes product cost, packaging, shipping and fees net of recoveries. Include
                  return freight, damaged stock and failed deliveries. Exclude the discount and
                  message cost. Use the same tax basis as list price. Do not analyse unresolved
                  orders.
                </p>
              </details>
              <fieldset disabled={pending || busy}>
                <CSV type="outcomes" label="Settled outcomes CSV" change={setFile} />
                <label className="check">
                  <input type="checkbox" required />I confirmed final returns, the agreed prices,
                  complete costs and comparable delivery. No overlapping promotions or reassignment.
                </label>
                <button className="primary">Calculate contribution →</button>
              </fieldset>
            </section>
          </>
        )}
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
function App() {
  const [demo, setDemo] = useState(),
    [plan, setPlan] = useState(),
    [report, setReport] = useState();
  const [page, setPage] = useState("example"), [failure, setFailure] = useState("");
  useEffect(() => {
    example().then(setDemo).catch((e) => setFailure(e.message));
  }, []);
  const navigate = (to) => {
    setPage(to);
    window.scrollTo(0, 0);
  };
  const open = (p) => {
    setPlan(p);
    setReport(null);
    navigate("results");
  };
  const showingDemo = page === "example" || page === "audience" && !plan;
  const active = showingDemo ? demo?.plan : plan;
  const data = page === "example" ? demo?.report : report;
  const nav = (key, title) => (
    <button
      aria-current={page === key ? "page" : undefined}
      onClick={() => navigate(key)}
    >
      {title}
    </button>
  );
  return (
    <>
      <header>
        <div className="wrap top">
          <div className="brand">
            <i aria-hidden="true" /> AIpersona <span>Launch pilot</span>
          </div>
          <div className="local">
            <i /> Local only · No uploads
          </div>
        </div>
      </header>
      <main className="wrap">
        <nav>
          {nav("example", "Example report")}
          {!plan && nav("start", "New pilot")}
          {nav("results", plan ? "Frozen plan" : "Open plan")}
          {plan && nav("audience", "Shortlist")}
          {report && nav("report", "Results")}
          {plan && (
            <button
              className="reset"
              onClick={() => {
                if (
                  window.confirm(
                    "Clear the current plan and results from this tab? Save your files first.",
                  )
                ) {
                  setPlan(null);
                  setReport(null);
                  navigate("start");
                }
              }}
            >
              Clear data
            </button>
          )}
        </nav>
        {showingDemo && (
          <div className="warning">
            <b>Illustrative data</b> Fictional fragrance launch. No brand results.
            {page === "audience"
              ? (
                <button className="link" onClick={() => navigate("example")}>
                  Back to report →
                </button>
              )
              : !plan && (
                <button className="link" onClick={() => navigate("start")}>Use your data →</button>
              )}
          </div>
        )}
        {failure && <p role="alert">{failure}</p>}
        {page === "start" && <Start go={open} />}
        {page === "results" && (
          <Readout
            key={plan?.id || "empty"}
            plan={plan}
            go={open}
            finish={(r) => {
              setReport(r);
              navigate("report");
            }}
          />
        )}
        {page === "audience" && active && <Audience plan={active} />}
        {(page === "example" || page === "report") && data && (
          <Report
            report={data}
            openAudience={() => navigate(page === "example" && plan ? "demoList" : "audience")}
          />
        )}
        {page === "demoList" && demo && (
          <>
            <p className="warning">Fictional example · Sample customers only</p>
            <Audience plan={demo.plan} />
          </>
        )}
        <footer>
          AIpersona &nbsp; / &nbsp; Single-SKU offer test &nbsp; · &nbsp; Files stay in this tab
          until you clear or reload it. Keep exports private.
        </footer>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")).render(<App />);
