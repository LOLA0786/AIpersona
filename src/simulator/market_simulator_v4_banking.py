"""
MarketSimulator V4 - Banking Grade
Adds: KYC friction, credit score, salary account, brand trust, Islamic finance
"""

import json
import random
import re
from pathlib import Path
from typing import List, Dict, Any


class BankingSimulatorV4:
    """Banking-grade simulator with financial product factors"""

    def __init__(self, persona_dir: str):
        self.persona_dir = Path(persona_dir)
        self.personas = self._load_personas()
        if not self.personas:
            raise ValueError("No personas loaded")
        print(f"✓ Loaded {len(self.personas)} personas")

    def _load_personas(self) -> List[Dict[str, Any]]:
        personas = []
        for pattern in ["IN-PER-*.json", "AE-PER-*.json", "AF-*.json"]:
            for f in self.persona_dir.glob(pattern):
                try:
                    personas.append(json.loads(f.read_text()))
                except Exception:
                    continue
        return personas

    def _detect_product_type(self, product: str) -> str:
        """Detect banking product type"""
        product_lower = product.lower()

        if any(w in product_lower for w in ["credit card", "card", "visa", "mastercard"]):
            return "credit_card"
        elif any(w in product_lower for w in ["loan", "lending", "borrow"]):
            return "loan"
        elif any(w in product_lower for w in ["savings", "fd", "deposit", "account"]):
            return "savings"
        elif any(w in product_lower for w in ["insurance", "term", "life cover"]):
            return "insurance"
        elif any(w in product_lower for w in ["investment", "mutual fund", "sip", "equity"]):
            return "investment"
        elif any(w in product_lower for w in ["upi", "wallet", "payment"]):
            return "payment"
        else:
            return "generic"

    def _extract_price(self, product: str) -> float:
        """Extract price from product description"""
        # Try various currency formats
        patterns = [
            r'₹\s*([0-9,]+)',
            r'AED\s*([0-9,]+)',
            r'\$\s*([0-9,]+)',
            r'([0-9,]+)\s*(?:rupees|inr|aed|usd)',
        ]

        for pattern in patterns:
            match = re.search(pattern, product, re.IGNORECASE)
            if match:
                price_str = match.group(1).replace(',', '')
                return float(price_str)

        # Default prices by product type
        product_type = self._detect_product_type(product)
        defaults = {
            "credit_card": 500,
            "loan": 50000,
            "savings": 0,
            "insurance": 10000,
            "investment": 5000,
            "payment": 0,
            "generic": 1000
        }
        return defaults.get(product_type, 1000)

    def _calculate_kyc_friction(self, product: str, persona: Dict) -> float:
        """KYC friction impact: -0.40 to +0.10"""
        product_lower = product.lower()
        age = persona.get("identity", {}).get("demographics", {}).get("age", 30)

        # Instant digital KYC (Aadhaar, biometric)
        if any(w in product_lower for w in ["instant", "digital kyc", "aadhaar", "video kyc"]):
            return 0.10  # Boost

        # Branch visit required
        elif any(w in product_lower for w in ["branch", "physical", "offline"]):
            if age < 35:
                return -0.40  # Young people hate branches
            elif age < 50:
                return -0.25  # Middle age less affected
            else:
                return -0.10  # Older folks okay with it

        # Documentation heavy
        elif any(w in product_lower for w in ["documents", "verification", "proof"]):
            return -0.20

        # No mention (assume moderate)
        else:
            return -0.05

    def _calculate_credit_score_impact(self, product: str, persona: Dict) -> float:
        """Credit score requirements: -0.35 to +0.15"""
        product_lower = product.lower()
        product_type = self._detect_product_type(product)

        # Products that need good credit
        if product_type in ["credit_card", "loan"]:
            # Assign simulated credit score based on income/age
            income = persona.get("identity", {}).get("income", {}).get("monthly_household_income_inr", 40000)
            age = persona.get("identity", {}).get("demographics", {}).get("age", 30)

            # High income + older = better credit
            if income > 80000 and age > 30:
                credit_score = random.randint(720, 850)  # Good credit
            elif income > 40000 and age > 25:
                credit_score = random.randint(650, 750)  # Fair credit
            else:
                credit_score = random.randint(550, 700)  # Mixed

            # High requirement product
            if any(w in product_lower for w in ["premium", "platinum", "exclusive"]):
                if credit_score > 750:
                    return 0.15  # Boost for qualified
                elif credit_score > 680:
                    return -0.10  # Small penalty
                else:
                    return -0.35  # Major penalty

            # Standard product
            else:
                if credit_score > 700:
                    return 0.10
                elif credit_score > 600:
                    return 0.00
                else:
                    return -0.20

        # No credit check needed
        else:
            return 0.05

    def _calculate_salary_account_boost(self, product: str, persona: Dict) -> float:
        """Salary account with same bank: +0.25"""
        product_lower = product.lower()

        # Check if existing customer mentioned
        if any(w in product_lower for w in ["existing customer", "salary account", "current account holder"]):
            return 0.25  # Big boost

        # Check if new customer penalty
        elif any(w in product_lower for w in ["new customer", "new to bank"]):
            return -0.15  # Penalty for cold start

        # Assume 30% of personas already have salary account (random)
        elif random.random() < 0.30:
            return 0.15  # Implied existing relationship

        else:
            return 0.00

    def _calculate_brand_trust(self, product: str, persona: Dict) -> float:
        """Brand trust: -0.10 to +0.30"""
        product_lower = product.lower()
        trust_bias = persona.get("persona_dna", {}).get("dimensions", {}).get("trust_bias", 50) / 100

        # Top brands (high trust)
        top_brands = ["hdfc", "icici", "axis", "sbi", "kotak", "emirates nbd", "adcb", "fnb"]
        if any(brand in product_lower for brand in top_brands):
            return 0.30 * trust_bias  # 0 to 0.30 based on persona

        # Mid-tier brands
        mid_brands = ["yes bank", "idfc", "indusind", "paytm", "phonepe", "jupiter"]
        if any(brand in product_lower for brand in mid_brands):
            return 0.15 * trust_bias

        # New fintech (lower trust)
        fintech_words = ["fintech", "new app", "startup", "launched"]
        if any(word in product_lower for word in fintech_words):
            return -0.10 + (0.15 * trust_bias)  # -0.10 to +0.05

        # Generic (moderate)
        else:
            return 0.10 * trust_bias

    def _calculate_islamic_finance(self, product: str, persona: Dict) -> float:
        """Islamic finance preference (UAE/GCC): +0.40 for Muslims"""
        product_lower = product.lower()
        nationality = persona.get("identity", {}).get("demographics", {}).get("nationality", "")

        # Islamic finance product
        if any(w in product_lower for w in ["islamic", "shariah", "halal", "murabaha", "ijara"]):
            # Muslim-majority nationalities
            if nationality in ["Emirati", "Egyptian", "Pakistani", "Bangladeshi", "Iranian", "Lebanese"]:
                return 0.40  # Strong preference
            else:
                return -0.20  # Non-Muslims may avoid

        # Interest-based (haram for strict Muslims)
        elif any(w in product_lower for w in ["interest", "apr", "% pa"]):
            if nationality in ["Emirati", "Egyptian"]:
                return -0.25  # Some Muslims avoid interest
            else:
                return 0.00

        else:
            return 0.00

    def _calculate_competitor_impact(self, product: str, persona: Dict) -> float:
        """Competitor products: -0.15"""
        product_lower = product.lower()

        # If already mentions competition
        if any(w in product_lower for w in ["vs", "compared to", "better than"]):
            return 0.05  # Slight boost if positioning against competitor

        # Assume 40% already have similar product
        elif random.random() < 0.40:
            return -0.15  # Switching cost

        else:
            return 0.00

    def _persona_score_banking(self, persona: Dict, product: str) -> float:
        """Calculate adoption with banking factors"""
        dna = persona.get("persona_dna", {}).get("dimensions", {})
        interest = persona.get("pains_and_goals", {}).get("category_interest", {})

        # Base score from category interest
        product_type = self._detect_product_type(product)
        base = interest.get("fintech", 60) / 100

        adoption = base

        # === CORE DNA FACTORS (from V3) ===
        price = self._extract_price(product)
        price_sens = dna.get("price_sensitivity", 50) / 100

        if price > 1000:
            adoption -= price_sens * 0.30
        elif price > 500:
            adoption -= price_sens * 0.15
        elif price == 0:
            adoption += 0.25

        trust = dna.get("trust_bias", 50) / 100
        adoption += (trust - 0.5) * 0.30

        skeptic = dna.get("skepticism_index", 50) / 100
        adoption -= skeptic * 0.20

        convenience = dna.get("convenience_drive", 70) / 100
        if "instant" in product.lower() or "online" in product.lower():
            adoption += convenience * 0.15

        # === BANKING-GRADE FACTORS (V4) ===
        kyc_impact = self._calculate_kyc_friction(product, persona)
        credit_impact = self._calculate_credit_score_impact(product, persona)
        salary_impact = self._calculate_salary_account_boost(product, persona)
        brand_impact = self._calculate_brand_trust(product, persona)
        islamic_impact = self._calculate_islamic_finance(product, persona)
        competitor_impact = self._calculate_competitor_impact(product, persona)

        adoption += kyc_impact
        adoption += credit_impact
        adoption += salary_impact
        adoption += brand_impact
        adoption += islamic_impact
        adoption += competitor_impact

        # Clamp to [0.05, 0.95]
        return max(0.05, min(0.95, adoption))

    def run(self, product: str, max_personas: int = 500, rounds: int = 1) -> Dict[str, Any]:
        """Run banking simulation"""
        selected = random.sample(self.personas, min(max_personas, len(self.personas)))

        scores = []
        votes = []

        for p in selected:
            score = self._persona_score_banking(p, product)
            scores.append(score)
            votes.append({
                "persona_id": p.get("persona_id"),
                "adoption_probability": score,
                "city": p.get("identity", {}).get("geo", {}).get("city", "Unknown"),
                "income": p.get("identity", {}).get("income", {}).get("monthly_household_income_inr", 0)
            })

        avg_adoption = sum(scores) / len(scores) if scores else 0
        divergence = (sum((s - avg_adoption) ** 2 for s in scores) / len(scores)) ** 0.5 if scores else 0

        # Segment analysis
        segments = self._segment_analysis(votes, product)

        return {
            "product": product,
            "product_type": self._detect_product_type(product),
            "result": {
                "adoption_probability": avg_adoption,
                "divergence": divergence,
                "sample_size": len(scores),
                "segments": segments
            },
            "banking_factors_enabled": True,
            "version": "v4_banking"
        }

    def _segment_analysis(self, votes: List[Dict], product: str) -> Dict[str, Any]:
        """Analyze by segments"""
        if not votes:
            return {}

        # Income segments
        high_income = [v for v in votes if v["income"] > 60000]
        mid_income = [v for v in votes if 30000 <= v["income"] <= 60000]
        low_income = [v for v in votes if v["income"] < 30000]

        def avg_adoption(segment):
            return sum(v["adoption_probability"] for v in segment) / len(segment) if segment else 0

        return {
            "by_income": {
                "high_income_60k_plus": {
                    "adoption": round(avg_adoption(high_income) * 100, 1),
                    "count": len(high_income)
                },
                "mid_income_30k_60k": {
                    "adoption": round(avg_adoption(mid_income) * 100, 1),
                    "count": len(mid_income)
                },
                "low_income_below_30k": {
                    "adoption": round(avg_adoption(low_income) * 100, 1),
                    "count": len(low_income)
                }
            },
            "best_segment": "high_income_60k_plus" if avg_adoption(high_income) > avg_adoption(mid_income) else "mid_income_30k_60k"
        }


if __name__ == "__main__":
    # Test with India market
    sim = BankingSimulatorV4("vaults/production_india/personas")

    print("\n" + "="*80)
    print("BANKING SIMULATOR V4 - TEST")
    print("="*80 + "\n")

    products = [
        "HDFC Credit Card: ₹499 annual fee, instant digital KYC, existing customers",
        "New fintech credit card: ₹0 fee, branch verification required",
        "Premium Platinum Card: ₹2999 fee, exclusive benefits, high credit score needed"
    ]

    for product in products:
        result = sim.run(product, max_personas=1000)
        print(f"Product: {product}")
        print(f"  Adoption: {result['result']['adoption_probability']*100:.1f}%")
        print(f"  Divergence: {result['result']['divergence']:.4f}")
        print(f"  Best Segment: {result['result']['segments']['best_segment']}")
        print(f"  High Income: {result['result']['segments']['by_income']['high_income_60k_plus']['adoption']}%")
        print()
