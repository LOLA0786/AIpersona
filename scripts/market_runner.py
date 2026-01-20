#!/usr/bin/env python3
import json, argparse, random
from datetime import datetime
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

class MarketRunner:
    def __init__(self, personas_dir="data/personas/"):
        self.personas_dir = Path(personas_dir)
        self.personas = self._load_personas()
        print(f"✓ Loaded {len(self.personas)} personas")

    def _load_personas(self):
        personas = []
        for pfile in self.personas_dir.glob("IN-PER-*.json"):
            with open(pfile, "r", encoding="utf-8") as f:
                personas.append(json.load(f))
        return personas

    def filter_personas(self, target="all", limit=None):
        if target in ["all", None]:
            filtered = self.personas
        else:
            filtered = []
            for p in self.personas:
                if target in p["identity"]["geo"]["city_tier"]:
                    filtered.append(p)
        if limit and len(filtered) > limit:
            filtered = random.sample(filtered, limit)
        return filtered

    def simulate_vote(self, persona, product, round_num, previous_votes=None):
        dna = persona["persona_dna"]["dimensions"]
        psy = persona["psychology"]

        base = (
            dna["trust_bias"] * 0.3 +
            (100 - dna["skepticism_index"]) * 0.2 +
            dna["convenience_drive"] * 0.2 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.3
        ) / 100.0

        trust_adj = 0.0
        price_adj = 0.0

        if "free" in product.lower() or "0%" in product.lower():
            price_adj = (dna["price_sensitivity"]/100.0)*0.15
        elif "premium" in product.lower() or "₹" in product:
            price_adj = -(dna["price_sensitivity"]/100.0)*0.10

        if "rbi" in product.lower() or "bank" in product.lower():
            trust_adj = (psy["india_specific_traits"]["trust_in_institutions"]/100.0)*0.10

        adoption = max(0.0, min(1.0, base + trust_adj + price_adj))

        trust = (
            psy["india_specific_traits"]["trust_in_institutions"] * 0.4 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.4 +
            dna["trust_bias"] * 0.2
        ) / 100.0

        if previous_votes and round_num > 1:
            upd = persona["market_profile"]["belief_update_rate"]
            avg = sum(v["vote"]["adoption_prob"] for v in previous_votes)/len(previous_votes)
            adoption = adoption*(1-upd) + avg*upd

        return {
            "market_id":"",
            "round": round_num,
            "persona_id": persona["persona_id"],
            "agent_id": persona["agent_id"],
            "vote": {"adoption_prob": round(adoption,3), "trust_prob": round(trust,3)},
            "confidence": round(max(0.3, min(0.95, psy["decision_style"]["risk_tolerance"]/100 + random.uniform(-0.15,0.15))),3),
            "rationale_short": random.choice(persona["voice"]["sample_phrases"]) if persona.get("voice") else "ok",
            "tags": [],
            "token_spent": random.randint(150, 350),
            "ts": datetime.utcnow().isoformat()+"Z"
        }

    def run_market(self, product, target="all", rounds=3, personas_limit=None):
        selected = self.filter_personas(target, personas_limit)
        if not selected:
            print("⚠ No personas found")
            return None

        market_id = f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        all_votes = []
        summaries = []

        for r in range(1, rounds+1):
            r_votes = []
            for p in selected:
                v = self.simulate_vote(p, product, r, all_votes if r>1 else None)
                v["market_id"] = market_id
                r_votes.append(v)
            all_votes.extend(r_votes)

            avg_adopt = sum(v["vote"]["adoption_prob"] for v in r_votes)/len(r_votes)
            avg_trust = sum(v["vote"]["trust_prob"] for v in r_votes)/len(r_votes)
            summaries.append({"round": r, "avg_adoption_prob": round(avg_adopt,3), "avg_trust_prob": round(avg_trust,3), "votes_count": len(r_votes)})
            print(f"Round {r}: Adoption {avg_adopt:.1%} | Trust {avg_trust:.1%}")

        final_votes = all_votes[-len(selected):]
        final_adopt = sum(v["vote"]["adoption_prob"] for v in final_votes)/len(final_votes)
        final_trust = sum(v["vote"]["trust_prob"] for v in final_votes)/len(final_votes)

        return {
            "market_id": market_id,
            "product": product,
            "target_segment": target,
            "rounds": rounds,
            "personas_count": len(selected),
            "created_at": datetime.utcnow().isoformat()+"Z",
            "final_prediction": {
                "adoption_probability": round(final_adopt,3),
                "trust_probability": round(final_trust,3)
            },
            "round_summaries": summaries,
            "all_votes": all_votes
        }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", required=True)
    ap.add_argument("--target", default="all")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--personas", type=int, default=None)
    ap.add_argument("--personas-dir", default="data/personas/")
    ap.add_argument("--output", default="results/")
    args = ap.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    runner = MarketRunner(args.personas_dir)
    result = runner.run_market(args.product, args.target, args.rounds, args.personas)
    if not result:
        return

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_file = out / f"market_{ts}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved result: {out_file}")

if __name__ == "__main__":
    main()
