import { useEffect, useState } from "react";
import "./price.css";

const examples = {
  india: "299, 349, 399",
  uae: "29, 49, 69",
  kenya: "499, 699, 899",
  nigeria: "999, 1499, 1999",
  egypt: "79, 99, 129",
  "south-africa": "99, 149, 199",
};
const title = (s) =>
  s === "uae"
    ? "UAE"
    : s
        .split("-")
        .map((w) => w[0].toUpperCase() + w.slice(1))
        .join(" ");
const number = (n) => n.toLocaleString("en-US");
const initial = {
  market: "india",
  category: "food",
  prices: examples.india,
  budget: "1",
  threshold: "60",
};

function hundredths(value) {
  const [whole, fraction = ""] = value.trim().split(".");
  if (!/^\d+(\.\d{1,2})?$/.test(value.trim())) return NaN;
  return Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
}

function scenario(form, currency) {
  const prices = form.prices.split(",").map(hundredths);
  if (
    prices.length > 5 ||
    prices.some((p) => !p || p > 1e9) ||
    new Set(prices).size !== prices.length
  )
    throw Error(
      "Enter 1–5 different prices from 0.01 to 10,000,000. Use a comma between prices and up to two decimals.",
    );
  const budget = hundredths(form.budget);
  if (!budget || budget > 10000)
    throw Error("Enter a monthly budget between 0.01% and 100%.");
  return {
    market: form.market,
    currency,
    category: form.category,
    prices_minor: prices,
    budget_bps: budget,
    min_interest: Number(form.threshold),
  };
}

async function request(url, options) {
  const res = await fetch(url, options);
  if (!res.ok)
    throw Error(
      res.status === 422
        ? "Check the inputs for this market."
        : "The panel API is unavailable. Please retry.",
    );
  const data = await res.json();
  if (data.engine !== "aipersona-budget-v2")
    throw Error("This API does not support panel comparisons.");
  return data;
}

function Report({ data }) {
  const { currency, results, panel_size: size, interested } = data;
  const amount = (p) =>
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency,
      maximumFractionDigits: 2,
      minimumFractionDigits: p % 100 ? 2 : 0,
    }).format(p / 100);
  const first = results[0],
    last = results.at(-1);
  const pct = (n) => ((100 * n) / size).toFixed(1) + "%";
  const download =
    "data:application/json;charset=utf-8," +
    encodeURIComponent(JSON.stringify(data, null, 2));
  return (
    <section className="report" aria-live="polite">
      <div className="split">
        <div className="eyebrow">
          {title(data.market)} &nbsp; / &nbsp; {title(data.category)}
        </div>
        <a
          className="export"
          href={download}
          download="aipersona-price-test.json"
        >
          Export JSON ↓
        </a>
      </div>
      <h2>
        {number(interested)} <span>of {number(size)} profiles</span>
      </h2>
      <p>meet the category interest threshold of {data.min_interest}/100.</p>
      <div className="chart">
        <div className="row legend">
          <span>Price</span>
          <span>Within budget</span>
          <span>Count</span>
          <span>Panel %</span>
        </div>
        {results.map((r) => (
          <div key={r.price_minor} className="row">
            <strong>{amount(r.price_minor)}</strong>
            <div className="bar" aria-hidden="true">
              <div className="cap" style={{ width: pct(interested) }} />
              <div className="fill" style={{ width: pct(r.in_budget) }} />
            </div>
            <strong>{number(r.in_budget)}</strong>
            <span>{pct(r.in_budget)}</span>
          </div>
        ))}
      </div>
      <div className="key">
        <span>Meets both criteria</span>
        <span>Over budget</span>
        <span>Below interest cutoff</span>
      </div>
      <div className="takeaway">
        <div className="eyebrow">What changes</div>
        {results.length > 1 ? (
          <p>
            At {amount(last.price_minor)},{" "}
            <b>
              {last.lost_vs_lowest
                ? number(last.lost_vs_lowest) + " fewer profiles"
                : "the same number of profiles"}
            </b>{" "}
            meet both criteria {last.lost_vs_lowest ? "than" : "as"} at{" "}
            {amount(first.price_minor)}.
          </p>
        ) : (
          <p>
            At {amount(first.price_minor)},{" "}
            <b>{number(interested - first.in_budget)} interested profiles</b>{" "}
            exceed the budget.
          </p>
        )}
        <small>
          Budget per purchase is {data.budget_bps / 100}% of each profile’s
          monthly income.
        </small>
      </div>
    </section>
  );
}

export default function App() {
  const [meta, setMeta] = useState(null);
  const [form, setForm] = useState(initial);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(true);
  const [retry, setRetry] = useState(0);
  const update = (key, value) =>
    setForm((prev) => ({
      ...prev,
      [key]: value,
      ...(key === "market" ? { prices: examples[value] } : {}),
    }));
  async function compare(event, inputs, info, signal) {
    event?.preventDefault();
    setBusy(true);
    setError("");
    try {
      const currency = info.markets.find(
        (m) => m.market === inputs.market,
      ).currency;
      const body = scenario(inputs, currency);
      const data = await request("/v2/price-test", {
        method: "POST",
        signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      if (!signal?.aborted) setResult({ data, inputs });
    } catch (e) {
      if (!signal?.aborted) setError(e.message);
    } finally {
      if (!signal?.aborted) setBusy(false);
    }
  }
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    setBusy(true);
    setError("");
    request("/v2/markets", { signal })
      .then((info) => {
        if (signal.aborted) return;
        setMeta(info);
        compare(null, initial, info, signal);
      })
      .catch(() => {
        if (!signal.aborted) {
          setError("Could not load the panels. Check the API and retry.");
          setBusy(false);
        }
      });
    return () => controller.abort();
  }, [retry]);

  const currency = meta?.markets.find(
    (m) => m.market === form.market,
  )?.currency;
  return (
    <>
      <header>
        <div className="wrap split">
          <div className="logo">
            <i aria-hidden="true" />
            AIpersona
          </div>
          <nav>
            <a href="/launch.html">Launch pilot</a>
            <a href="/docs">API docs</a>
            <a href="https://github.com/LOLA0786/AIpersona">GitHub</a>
          </nav>
        </div>
      </header>
      <main className="wrap">
        <div className="eyebrow intro">Synthetic consumer panels</div>
        <h1>Who can afford each price?</h1>
        <p className="lead">
          Change the price while keeping the same shoppers and budget rule.
        </p>
        {!meta && (
          <p role="status">
            {error || "Loading profiles…"}{" "}
            {error && (
              <button onClick={() => setRetry(retry + 1)}>Retry</button>
            )}
          </p>
        )}
        {meta && (
          <div className="layout">
            <form onSubmit={(e) => compare(e, form, meta)}>
              <fieldset disabled={busy}>
                <div className="split">
                  <h3>Scenario</h3>
                  <button
                    type="button"
                    className="reset"
                    onClick={() => {
                      setForm(initial);
                      compare(null, initial, meta);
                    }}
                  >
                    Reset
                  </button>
                </div>
                <div className="fields">
                  <label>
                    Market
                    <select
                      value={form.market}
                      onChange={(e) => update("market", e.target.value)}
                    >
                      {meta.markets.map((m) => (
                        <option key={m.market} value={m.market}>
                          {title(m.market)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Category
                    <select
                      value={form.category}
                      onChange={(e) => update("category", e.target.value)}
                    >
                      {meta.categories.map((c) => (
                        <option key={c} value={c}>
                          {title(c)}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
                <label>
                  Prices ({currency})
                  <input
                    value={form.prices}
                    onChange={(e) => update("prices", e.target.value)}
                  />
                </label>
                <small>Separate up to five prices with commas.</small>
                <label>
                  Budget (% of monthly income)
                  <input
                    type="number"
                    min="0.01"
                    max="100"
                    required
                    step="0.01"
                    value={form.budget}
                    onChange={(e) => update("budget", e.target.value)}
                  />
                </label>
                <label>
                  <span className="split">
                    Minimum interest <b>{form.threshold} / 100</b>
                  </span>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={form.threshold}
                    onChange={(e) => update("threshold", e.target.value)}
                  />
                </label>
                {error && <p role="alert">{error}</p>}
                <button className="run" type="submit">
                  {busy ? "Comparing…" : "Compare prices"} <span>→</span>
                </button>
              </fieldset>
            </form>
            <div className="output">
              {result && result.inputs !== form && (
                <div className="pending">
                  Showing the previous comparison. Run again to apply your
                  edits.
                </div>
              )}
              {result ? (
                <Report data={result.data} />
              ) : (
                <p role="status">
                  {busy
                    ? "Counting profiles…"
                    : "Check the scenario and retry."}
                </p>
              )}
            </div>
          </div>
        )}
        <footer>
          These are generated profiles. Budget fit does not measure purchase
          intent or forecast sales.
        </footer>
      </main>
    </>
  );
}
