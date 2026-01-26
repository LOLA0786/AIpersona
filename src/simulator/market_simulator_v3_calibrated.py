"""
market_simulator_v3_calibrated.py
Fixed market simulator with proper divergence (0.15-0.30 range)
"""

import json
import random
from pathlib import Path
from typing import List, Dict, Any
import re


class MarketSimulatorV3:
    """Calibrated simulator with realistic divergence"""
    
    def __init__(self, persona_dir: str):
        self.persona_dir = Path(persona_dir)
        self.personas = self._load_personas()
        if not self.personas:
            raise ValueError("No personas loaded")
        print(f"✓ Loaded {len(self.personas)} personas")
    
    def _load_personas(self) -> List[Dict[str, Any]]:
        personas = []
        # Support all persona formats: IN-PER-*.json, AE-PER-*.json, AF-*-*.json
        for pattern in ["IN-PER-*.json", "AE-PER-*.json", "AF-*.json"]:
            for f in self.persona_dir.glob(pattern):
                try:
                    data = json.loads(f.read_text())
                    personas.append(data)
                except Exception:
                    continue
        return personas
    
    def _persona_score(self, persona: Dict, product: str) -> float:
        """Calculate adoption probability using DNA with ADDITIVE adjustments"""
        dna = persona.get("persona_dna", {}).get("dimensions", {})
        psych = persona.get("psychology", {})
        interest = persona.get("pains_and_goals", {}).get("category_interest", {})
        geo = persona.get("identity", {}).get("geo", {})
        
        # Start with category interest
        if "beauty" in product.lower():
            base = interest.get("beauty", 50) / 100
        elif "health" in product.lower():
            base = interest.get("health", 50) / 100
        elif "food" in product.lower():
            base = interest.get("food", 50) / 100
        else:
            base = 0.5
        
        adoption = base
        
        # Price sensitivity (-0.3 to +0.1)
        price_sens = dna.get("price_sensitivity", 50) / 100
        price_match = re.search(r"₹(\d+)", product)
        if price_match:
            price = int(price_match.group(1))
            if price > 500:
                adoption -= price_sens * 0.30
            elif price < 100:
                adoption += (1 - price_sens) * 0.10
        
        # Trust bias (-0.2 to +0.2)
        trust = dna.get("trust_bias", 50) / 100
        adoption += (trust - 0.5) * 0.4
        
        # Skepticism (-0.25 to 0)
        skeptic = dna.get("skepticism_index", 50) / 100
        adoption -= skeptic * 0.25
        
        # Brand loyalty (0 to +0.15)
        loyalty = dna.get("brand_loyalty", 50) / 100
        adoption += loyalty * 0.12
        
        # City tier adjustment
        tier = geo.get("city_tier", "tier_2")
        if "premium" in product.lower():
            if tier == "tier_1":
                adoption += 0.10
            elif tier == "tier_3":
                adoption -= 0.15
        
        # Free products boost
        if "free" in product.lower() or "₹0" in product:
            adoption += 0.35
        
        # Door-to-door penalty
        if "door-to-door" in product.lower() or "door to door" in product.lower():
            adoption -= 0.40
        
        # Trusted platforms
        if any(p in product.lower() for p in ["amazon", "flipkart", "nykaa"]):
            adoption += 0.12
        
        # Random noise
        adoption += random.uniform(-0.04, 0.04)
        
        return max(0.05, min(0.95, adoption))
    
    def run(self, product: str, max_personas: int = 100, show_segments: bool = False) -> Dict[str, Any]:
        """Run simulation WITHOUT artificial convergence"""
        sample_size = min(max_personas, len(self.personas))
        sample = random.sample(self.personas, sample_size)
        
        scores = [self._persona_score(p, product) for p in sample]
        
        avg = sum(scores) / len(scores)
        divergence = (sum((s - avg) ** 2 for s in scores) / len(scores)) ** 0.5
        min_score = min(scores)
        max_score = max(scores)
        
        result = {
            "meta": {
                "engine": "market_simulator_v3_calibrated",
                "personas_used": len(sample),
                "product": product
            },
            "result": {
                "adoption_probability": round(avg, 4),
                "divergence": round(divergence, 4),
                "range": {"min": round(min_score, 4), "max": round(max_score, 4)},
                "confidence": "high" if divergence < 0.20 else "medium"
            },
            "sample_scores": [round(s, 3) for s in scores[:20]]
        }
        
        if show_segments:
            result["segments"] = self._segment_analysis(sample, scores)
        
        return result
    
    def _segment_analysis(self, personas: List[Dict], scores: List[float]) -> Dict[str, Any]:
        """Break down adoption by segments"""
        tier_scores = {"tier_1": [], "tier_2": [], "tier_3": []}
        
        for i, persona in enumerate(personas):
            tier = persona.get("identity", {}).get("geo", {}).get("city_tier", "tier_2")
            if tier in tier_scores:
                tier_scores[tier].append(scores[i])
        
        return {
            "by_tier": {
                tier: round(sum(s) / len(s), 3) if s else None
                for tier, s in tier_scores.items()
            }
        }


def test_simulator():
    """Test function to validate divergence"""
    sim = MarketSimulatorV3("vaults/production_56k/personas")
    
    print("\n" + "="*70)
    print("TESTING MARKET SIMULATOR V3 - CALIBRATED")
    print("="*70)
    
    # Test 1: Premium beauty
    print("\n[Test 1] Premium Vitamin C Serum ₹699")
    res = sim.run("Premium Vitamin C Serum ₹699", max_personas=1000, show_segments=True)
    print(f"  Adoption: {res['result']['adoption_probability']:.1%}")
    print(f"  Divergence: {res['result']['divergence']:.4f} {'✅' if res['result']['divergence'] > 0.12 else '❌'}")
    print(f"  Range: {res['result']['range']['min']:.1%} - {res['result']['range']['max']:.1%}")
    
    # Test 2: Free product
    print("\n[Test 2] Free ₹500 Amazon Voucher")
    res = sim.run("Free ₹500 Amazon voucher instant delivery", max_personas=1000)
    print(f"  Adoption: {res['result']['adoption_probability']:.1%} {'✅' if res['result']['adoption_probability'] > 0.70 else '❌'}")
    print(f"  Divergence: {res['result']['divergence']:.4f}")
    
    # Test 3: Expensive
    print("\n[Test 3] ₹99,999 Luxury Pen Door-to-Door")
    res = sim.run("₹99,999 luxury pen door-to-door sales", max_personas=1000)
    print(f"  Adoption: {res['result']['adoption_probability']:.1%} {'✅' if res['result']['adoption_probability'] < 0.25 else '❌'}")
    print(f"  Divergence: {res['result']['divergence']:.4f}")
    
    print("\n" + "="*70)
    print("✅ TEST COMPLETE")
    print("="*70 + "\n")


if __name__ == "__main__":
    test_simulator()
