"""
Bayesian Market Simulator - Probabilistic belief updating
Implements proper Bayesian inference for market predictions
"""

import json
import math
import random
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))


class BayesianMarketSimulator:
    """
    Bayesian market simulator with probabilistic belief updating

    Key differences from basic simulator:
    - Tracks belief distributions (not just point estimates)
    - Calculates confidence intervals
    - Measures consensus vs divergence
    - Provides optimistic/base/pessimistic scenarios
    """

    def __init__(self, personas_dir: str = "data/personas/"):
        self.personas_dir = Path(personas_dir)
        self.personas = self._load_personas()
        print(f"✓ Loaded {len(self.personas)} personas")

    def _load_personas(self) -> List[Dict]:
        """Load persona files"""
        personas = []
        for pfile in self.personas_dir.glob("IN-PER-*.json"):
            with open(pfile, "r", encoding="utf-8") as f:
                personas.append(json.load(f))
        return personas

    def filter_personas(self, target: str = "all", limit: int = None) -> List[Dict]:
        """Filter personas by criteria"""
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

    def calculate_prior_belief(self, persona: Dict, product: str) -> Tuple[float, float]:
        """
        Calculate prior belief (mean, std) for a persona

        Returns:
            Tuple of (prior_mean, prior_std)
        """
        dna = persona["persona_dna"]["dimensions"]
        psy = persona["psychology"]

        # Base adoption probability
        base = (
            dna["trust_bias"] * 0.3 +
            (100 - dna["skepticism_index"]) * 0.2 +
            dna["convenience_drive"] * 0.2 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.3
        ) / 100.0

        # Product-specific adjustments
        trust_adj = 0.0
        price_adj = 0.0

        if "free" in product.lower() or "0%" in product.lower():
            price_adj = (dna["price_sensitivity"] / 100.0) * 0.15
        elif "premium" in product.lower() or "₹" in product:
            price_adj = -(dna["price_sensitivity"] / 100.0) * 0.10

        if "rbi" in product.lower() or "bank" in product.lower():
            trust_adj = (psy["india_specific_traits"]["trust_in_institutions"] / 100.0) * 0.10

        prior_mean = max(0.0, min(1.0, base + trust_adj + price_adj))

        # Prior uncertainty based on personality
        # More neurotic = higher uncertainty
        # Lower conscientiousness = higher uncertainty
        uncertainty_factor = (
            psy["big_five"]["neuroticism"] * 0.5 +
            (100 - psy["big_five"]["conscientiousness"]) * 0.3 +
            dna["skepticism_index"] * 0.2
        ) / 100.0

        prior_std = 0.10 + (uncertainty_factor * 0.15)  # Range: 0.10 to 0.25

        return prior_mean, prior_std

    def bayesian_update(
        self,
        prior_mean: float,
        prior_std: float,
        evidence_values: List[float],
        evidence_weight: float
    ) -> Tuple[float, float]:
        """
        Bayesian belief update

        P(adoption | evidence) ∝ P(evidence | adoption) * P(adoption)

        Args:
            prior_mean: Prior belief mean
            prior_std: Prior belief std dev
            evidence_values: List of other personas' beliefs
            evidence_weight: Weight of evidence (0-1)

        Returns:
            Tuple of (posterior_mean, posterior_std)
        """
        if not evidence_values:
            return prior_mean, prior_std

        # Calculate evidence mean and std
        evidence_mean = sum(evidence_values) / len(evidence_values)
        evidence_std = (sum((x - evidence_mean) ** 2 for x in evidence_values) / len(evidence_values)) ** 0.5

        # Add small epsilon to avoid division by zero
        prior_std = max(prior_std, 0.01)
        evidence_std = max(evidence_std, 0.01)

        # Bayesian update (conjugate prior for normal distributions)
        prior_precision = 1 / (prior_std ** 2)
        evidence_precision = (evidence_weight / (evidence_std ** 2))

        posterior_precision = prior_precision + evidence_precision
        posterior_variance = 1 / posterior_precision

        posterior_mean = posterior_variance * (
            prior_precision * prior_mean +
            evidence_precision * evidence_mean
        )

        posterior_std = posterior_variance ** 0.5

        # Clip to [0, 1] range
        posterior_mean = max(0.0, min(1.0, posterior_mean))
        posterior_std = max(0.01, min(0.30, posterior_std))

        return posterior_mean, posterior_std

    def simulate_persona_vote(
        self,
        persona: Dict,
        product: str,
        round_num: int,
        previous_round_beliefs: List[float] = None
    ) -> Dict[str, Any]:
        """
        Simulate a persona's vote with Bayesian updating

        Args:
            persona: Persona dict
            product: Product description
            round_num: Current round number
            previous_round_beliefs: Beliefs from previous round

        Returns:
            Dict with vote info including belief distribution
        """
        # Get prior belief
        prior_mean, prior_std = self.calculate_prior_belief(persona, product)

        # Update belief if we have evidence from previous rounds
        if previous_round_beliefs and round_num > 1:
            update_rate = persona["market_profile"]["belief_update_rate"]
            posterior_mean, posterior_std = self.bayesian_update(
                prior_mean,
                prior_std,
                previous_round_beliefs,
                update_rate
            )
        else:
            posterior_mean = prior_mean
            posterior_std = prior_std

        # Calculate trust probability (independent)
        psy = persona["psychology"]
        dna = persona["persona_dna"]["dimensions"]
        trust = (
            psy["india_specific_traits"]["trust_in_institutions"] * 0.4 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.4 +
            dna["trust_bias"] * 0.2
        ) / 100.0

        # Calculate confidence based on uncertainty
        # Lower std = higher confidence
        confidence = max(0.3, min(0.95, 1.0 - posterior_std * 2))

        return {
            "market_id": "",
            "round": round_num,
            "persona_id": persona["persona_id"],
            "agent_id": persona["agent_id"],
            "vote": {
                "adoption_prob": round(posterior_mean, 3),
                "trust_prob": round(trust, 3)
            },
            "belief_distribution": {
                "mean": round(posterior_mean, 3),
                "std": round(posterior_std, 3),
                "confidence_interval_95": [
                    round(max(0.0, posterior_mean - 1.96 * posterior_std), 3),
                    round(min(1.0, posterior_mean + 1.96 * posterior_std), 3)
                ]
            },
            "confidence": round(confidence, 3),
            "rationale_short": random.choice(persona["voice"]["sample_phrases"]) if persona.get("voice") else "ok",
            "tags": [],
            "token_spent": random.randint(150, 350),
            "ts": datetime.utcnow().isoformat() + "Z"
        }

    def run_market(
        self,
        product: str,
        target: str = "all",
        rounds: int = 7,
        personas_limit: int = None
    ) -> Dict[str, Any]:
        """
        Run Bayesian prediction market

        Args:
            product: Product description
            target: Target segment (all, tier_1, tier_2, tier_3)
            rounds: Number of market rounds
            personas_limit: Limit number of personas

        Returns:
            Complete market result with Bayesian statistics
        """
        selected = self.filter_personas(target, personas_limit)
        if not selected:
            print("⚠ No personas found")
            return None

        market_id = f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        all_votes = []
        summaries = []

        for r in range(1, rounds + 1):
            r_votes = []

            # Get previous round beliefs for Bayesian updating
            if r > 1:
                prev_votes = [v for v in all_votes if v["round"] == r - 1]
                prev_beliefs = [v["vote"]["adoption_prob"] for v in prev_votes]
            else:
                prev_beliefs = None

            # Simulate votes for this round
            for p in selected:
                v = self.simulate_persona_vote(p, product, r, prev_beliefs)
                v["market_id"] = market_id
                r_votes.append(v)

            all_votes.extend(r_votes)

            # Calculate round statistics
            means = [v["belief_distribution"]["mean"] for v in r_votes]
            stds = [v["belief_distribution"]["std"] for v in r_votes]
            confidences = [v["confidence"] for v in r_votes]

            avg_mean = sum(means) / len(means)
            avg_std = sum(stds) / len(stds)
            avg_confidence = sum(confidences) / len(confidences)

            # Calculate divergence (measure of disagreement)
            divergence = (sum((m - avg_mean) ** 2 for m in means) / len(means)) ** 0.5

            avg_trust = sum(v["vote"]["trust_prob"] for v in r_votes) / len(r_votes)

            summaries.append({
                "round": r,
                "avg_adoption_prob": round(avg_mean, 3),
                "avg_uncertainty": round(avg_std, 3),
                "divergence": round(divergence, 3),
                "avg_confidence": round(avg_confidence, 3),
                "avg_trust_prob": round(avg_trust, 3),
                "votes_count": len(r_votes)
            })

            print(f"Round {r}: "
                  f"Adoption {avg_mean:.1%} ± {1.96 * avg_std:.1%} | "
                  f"Divergence {divergence:.3f} | "
                  f"Confidence {avg_confidence:.1%}")

        # Calculate final prediction with confidence bands
        final_votes = [v for v in all_votes if v["round"] == rounds]
        final_means = [v["belief_distribution"]["mean"] for v in final_votes]
        final_stds = [v["belief_distribution"]["std"] for v in final_votes]

        final_mean = sum(final_means) / len(final_means)
        final_std = sum(final_stds) / len(final_stds)
        final_divergence = (sum((m - final_mean) ** 2 for m in final_means) / len(final_means)) ** 0.5

        # Calculate scenarios
        optimistic = min(1.0, final_mean + 1.0 * final_std)
        base = final_mean
        pessimistic = max(0.0, final_mean - 1.0 * final_std)

        # Calculate confidence in prediction
        # High confidence = low std and low divergence
        prediction_confidence = max(0.0, min(1.0, 1.0 - (final_std + final_divergence) / 2))

        if prediction_confidence > 0.75:
            confidence_label = "HIGH"
        elif prediction_confidence > 0.50:
            confidence_label = "MEDIUM"
        else:
            confidence_label = "LOW"

        final_trust = sum(v["vote"]["trust_prob"] for v in final_votes) / len(final_votes)

        return {
            "market_id": market_id,
            "product": product,
            "target_segment": target,
            "rounds": rounds,
            "personas_count": len(selected),
            "created_at": datetime.utcnow().isoformat() + "Z",
            "bayesian_prediction": {
                "adoption_probability": round(final_mean, 3),
                "uncertainty": round(final_std, 3),
                "confidence_interval_95": [
                    round(max(0.0, final_mean - 1.96 * final_std), 3),
                    round(min(1.0, final_mean + 1.96 * final_std), 3)
                ],
                "scenarios": {
                    "optimistic": round(optimistic, 3),
                    "base": round(base, 3),
                    "pessimistic": round(pessimistic, 3)
                },
                "divergence": round(final_divergence, 3),
                "consensus_strength": round(1.0 - final_divergence, 3),
                "confidence": round(prediction_confidence, 3),
                "confidence_label": confidence_label,
                "trust_probability": round(final_trust, 3)
            },
            "round_summaries": summaries,
            "all_votes": all_votes
        }
