#!/usr/bin/env python3
import argparse, json
from datetime import datetime
from scripts.privatevault_layer import VaultManager
from scripts.uaal_layer import UAALAuthorizer
from scripts.intent_engine import IntentEngine

class IntegratedMarketRunner:
    def __init__(self, vault_id, governance_enabled=True, cost_optimization=True, budget_usd=10.0):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=True)
        self.uaal = UAALAuthorizer(vault_id=vault_id) if governance_enabled else None
        self.intent = IntentEngine(budget_usd=budget_usd, enable_cache=True) if cost_optimization else None
        self.governance_enabled = governance_enabled
        self.cost_optimization = cost_optimization
        print("✓ Integrated Market Runner initialized")

    def load_personas(self, count):
        personas=[]
        for i in range(1, count+1):
            pid=f"IN-PER-{i:06d}"
            p=self.vault.retrieve_persona(pid)
            if p:
                personas.append(p)
        return personas

    def run_market(self, product, rounds=3, personas_count=100):
        personas = self.load_personas(personas_count)
        if not personas:
            print("❌ No personas in vault. Run persona_generator_v2 first.")
            return None

        market_id=f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        votes=[]

        for r in range(1, rounds+1):
            for persona in personas[:50]:  # cap for demo speed
                dna = persona.get("persona_dna",{}).get("dimensions",{})
                trust = dna.get("trust_bias",50)/100
                price = dna.get("price_sensitivity",50)/100
                adoption = trust*0.6 + (1-price)*0.4

                vote={"adoption_prob": adoption, "trust_prob": trust, "confidence": 0.65}

                if self.uaal:
                    action={"type":"persona_vote","persona_id": persona["persona_id"], "vote": vote}
                    auth=self.uaal.authorize_action(action)
                    if not auth["authorized"]:
                        continue

                if self.intent:
                    complexity="simple" if adoption<0.3 or adoption>0.7 else "complex"
                    rr=self.intent.execute("persona_rationale", f"Rationale for adoption={adoption:.2f}", complexity=complexity)
                    vote["rationale"]=rr["response"]
                    vote["llm_cost"]=rr["cost_usd"]
                    vote["model_used"]=rr["model_used"]
                votes.append(vote)

        avg_adopt=sum(v["adoption_prob"] for v in votes)/len(votes)
        avg_trust=sum(v["trust_prob"] for v in votes)/len(votes)

        result={
            "market_id": market_id,
            "vault_id": self.vault.vault_id,
            "product": product,
            "rounds": rounds,
            "votes_collected": len(votes),
            "final_prediction":{"adoption_probability": round(avg_adopt,3), "trust_probability": round(avg_trust,3)},
            "cost_stats": self.intent.stats() if self.intent else None,
            "created_at": datetime.utcnow().isoformat()+"Z"
        }

        self.vault.store_market_result(result, market_id)
        print("✅ Market stored in vault:", market_id)
        return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--product", required=True)
    ap.add_argument("--vault-id", default="client_default")
    ap.add_argument("--governance", default="true")
    ap.add_argument("--optimize-cost", default="true")
    ap.add_argument("--budget", type=float, default=10.0)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--personas", type=int, default=100)
    args=ap.parse_args()

    runner=IntegratedMarketRunner(
        vault_id=args.vault_id,
        governance_enabled=args.governance.lower()=="true",
        cost_optimization=args.optimize_cost.lower()=="true",
        budget_usd=args.budget
    )
    runner.run_market(args.product, args.rounds, args.personas)

if __name__=="__main__":
    main()
