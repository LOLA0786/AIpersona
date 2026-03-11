import { useState, useEffect } from "react";

const STEPS = [
  "Validating PAN signal",
  "Cross-referencing mobile footprint",
  "Inferring income & life stage",
  "Scoring credit behavior",
  "Mapping product-fit & intent",
  "Generating outreach strategy",
  "Assembling persona profile"
];

const riskColor = s => s < 40 ? "#10b981" : s < 65 ? "#f59e0b" : "#ef4444";
const intentColor = s => s > 75 ? "#10b981" : s > 50 ? "#f59e0b" : "#ef4444";
const CREDIT_COLORS = {
  "A+": "#10b981", "A": "#34d399", "A-": "#6ee7b7",
  "B+": "#f59e0b", "B": "#fbbf24", "B-": "#f97316", "C": "#ef4444"
};

function Bar({ value, color }) {
  return (
    <div style={{ height: 7, background: "#0f172a", borderRadius: 4, overflow: "hidden" }}>
      <div style={{ height: "100%", width: `${value}%`, background: color, borderRadius: 4, transition: "width 1.2s ease" }} />
    </div>
  );
}

export default function BajajPersonaEngine() {
  const [step, setStep] = useState("input");
  const [form, setForm] = useState({ name: "", pan: "", mobile: "" });
  const [loadIdx, setLoadIdx] = useState(0);
  const [persona, setPersona] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (step !== "loading") return;
    let i = 0;
    const timer = setInterval(() => {
      if (i < STEPS.length) { setLoadIdx(i); i++; }
      else clearInterval(timer);
    }, 580);
    return () => clearInterval(timer);
  }, [step]);

  async function generate() {
    if (!form.name.trim() || !form.pan.trim() || !form.mobile.trim()) {
      setError("All 3 fields required.");
      return;
    }

    setError("");
    setStep("loading");

    await new Promise(r => setTimeout(r, 4200));

    try {
      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 1000,
          messages: [{
            role: "user",
            content: `You are AIpersona for Bajaj Finance India. Given Name, PAN, Mobile — generate a realistic synthetic customer persona for a potential Bajaj Finance borrower.

Name: ${form.name}
PAN: ${form.pan}
Mobile: ${form.mobile}

Return ONLY raw JSON (no markdown, no backticks):
{"segment":"Rising Professional / Urban Millennial / Semi-Urban Aspirant / Rural Emerging / Senior Stable / Self-Employed Growth","age":integer,"city":"Indian city","state":"Indian state","occupation":"job title","creditBand":"A+ or A or A- or B+ or B or B- or C","incomeEstimate":"₹8–12L p.a.","riskScore":integer,"intentScore":integer,"productFit":["Product1","Product2","Product3"],"behaviorTags":["tag1","tag2","tag3","tag4"],"lifeStage":"Young Family","outreachWindow":"Weekdays 7–9 PM","bestChannel":"WhatsApp > SMS > Call","nudge":"one punchy sales sentence","keyInsight":"one financial observation","confidenceScore":integer,"monthlyEMICapacity":"₹8,000–12,000"}`
          }]
        })
      });

      const data = await response.json();
      const raw = data.content.map(b => b.text || "").join("").replace(/```json|```/g, "").trim();
      const parsed = JSON.parse(raw);

      setPersona({ ...parsed, inputName: form.name, inputPan: form.pan });
      setStep("result");

    } catch {
      setError("Generation failed. Please retry.");
      setStep("input");
    }
  }

  const C = { bg: "#0a0f1e", card: "#111827", border: "#1f2937", text: "#e2e8f0", muted: "#6b7280" };

  return (
    <div style={{ minHeight: "100vh", background: C.bg, fontFamily: "system-ui, sans-serif", color: C.text, padding: "20px 16px", boxSizing: "border-box" }}>

      <div style={{ textAlign: "center", marginBottom: 24 }}>
        <div style={{ display: "flex", justifyContent: "center", gap: 10, marginBottom: 8 }}>
          <div style={{ background: "#1e3a8a", borderRadius: 6, padding: "3px 10px", fontSize: 11, fontWeight: 700, color: "#93c5fd" }}>BAJAJ FINANCE</div>
          <span style={{ color: "#374151" }}>×</span>
          <div style={{ background: "#312e81", borderRadius: 6, padding: "3px 10px", fontSize: 11, fontWeight: 700, color: "#a5b4fc" }}>AIPERSONA</div>
        </div>
        <h1 style={{ fontSize: 22, fontWeight: 800 }}>Persona Intelligence Engine</h1>
        <p style={{ color: C.muted, fontSize: 13 }}>3 KYC inputs → Full behavioral persona + sales strategy</p>
      </div>

      {step === "input" && (
        <div style={{ maxWidth: 440, margin: "0 auto" }}>
          <div style={{ background: C.card, border: `1px solid ${C.border}`, borderRadius: 16, padding: 24 }}>

            {[
              ["name", "Full Name", "e.g. Rahul Mehta"],
              ["pan", "PAN Number", "ABCDE1234F"],
              ["mobile", "Mobile Number", "98XXXXXXXX"]
            ].map(([field, label, placeholder]) => (
              <div key={field} style={{ marginBottom: 14 }}>
                <label style={{ fontSize: 11, color: C.muted }}>{label}</label>
                <input
                  value={form[field]}
                  onChange={e => setForm(v => ({ ...v, [field]: e.target.value }))}
                  placeholder={placeholder}
                  style={{ width: "100%", background: C.bg, border: `1px solid ${C.border}`, borderRadius: 10, padding: "11px 14px", color: C.text }}
                />
              </div>
            ))}

            {error && <p style={{ color: "#ef4444" }}>{error}</p>}

            <button
              onClick={generate}
              style={{ width: "100%", background: "#1d4ed8", border: "none", borderRadius: 12, padding: 13, color: "#fff", fontWeight: 700 }}
            >
              Generate Persona →
            </button>

          </div>
        </div>
      )}

      {step === "loading" && (
        <div style={{ maxWidth: 420, margin: "0 auto" }}>
          <div style={{ background: C.card, borderRadius: 16, padding: 28 }}>
            {STEPS.map((msg, i) => (
              <div key={i} style={{ padding: 8, color: i <= loadIdx ? "#93c5fd" : "#374151" }}>
                {msg}
              </div>
            ))}
          </div>
        </div>
      )}

      {step === "result" && persona && (
        <div style={{ maxWidth: 700, margin: "0 auto", background: C.card, borderRadius: 14, padding: 20 }}>
          <h2>{persona.inputName}</h2>
          <p>{persona.city}, {persona.state}</p>

          <div style={{ marginTop: 20 }}>
            <p>Risk Score: {persona.riskScore}</p>
            <Bar value={persona.riskScore} color={riskColor(persona.riskScore)} />
          </div>

          <div style={{ marginTop: 20 }}>
            <p>Intent Score: {persona.intentScore}</p>
            <Bar value={persona.intentScore} color={intentColor(persona.intentScore)} />
          </div>
        </div>
      )}

    </div>
  );
}
