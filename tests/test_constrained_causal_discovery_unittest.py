import json
import random
import unittest

from src.math_stack.causal_sensitivity import (
    CausalQuestion,
    CausalSensitivityEngine,
    CausalSpecificationError,
    EdgeChange,
    EdgeOperation,
    evaluate_do_mean,
    propose_graph_alternative,
)
from src.math_stack.constrained_causal_discovery import (
    ConstrainedDiscoveryEngine,
    DiscoveryConstraints,
    EvidenceSource,
)


def constraints():
    return DiscoveryConstraints(
        temporal_tiers=(
            ("ad_exposure",),
            ("brand_trust",),
            ("family_approval",),
            ("purchase_intent",),
        ),
        required_edges=(
            (
                "brand_trust",
                "purchase_intent",
            ),
        ),
        forbidden_edges=(
            (
                "ad_exposure",
                "purchase_intent",
            ),
        ),
        maximum_parents=2,
        minimum_bic_improvement=2.0,
        bootstrap_rounds=24,
        stability_threshold=0.75,
        ridge=1e-8,
    )


def observed_rows():
    generator = random.Random(89173)
    rows = []

    for _ in range(300):
        exposure = generator.gauss(
            0.0,
            1.0,
        )
        trust = (
            0.8 * exposure
            + generator.gauss(0.0, 0.12)
        )
        family = (
            0.7 * trust
            + generator.gauss(0.0, 0.12)
        )
        purchase = (
            0.6 * trust
            + 0.3 * family
            + generator.gauss(0.0, 0.12)
        )

        rows.append(
            {
                "ad_exposure": exposure,
                "brand_trust": trust,
                "family_approval": family,
                "purchase_intent": purchase,
            }
        )

    return rows


def proposal(
    *,
    source=EvidenceSource.OBSERVED_UNADJUSTED,
):
    return ConstrainedDiscoveryEngine().propose(
        rows=observed_rows(),
        constraints=constraints(),
        graph_id=(
            "cgraph_constrained_purchase_0001"
        ),
        evidence_source=source,
        bootstrap_seed=42017,
    )


class ConstrainedDiscoveryTests(unittest.TestCase):
    def test_required_reverse_temporal_edge_is_rejected(
        self,
    ):
        with self.assertRaisesRegex(
            CausalSpecificationError,
            "temporal ordering",
        ):
            DiscoveryConstraints(
                temporal_tiers=(
                    ("early_node",),
                    ("late_node",),
                ),
                required_edges=(
                    (
                        "late_node",
                        "early_node",
                    ),
                ),
                bootstrap_rounds=10,
            )

    def test_required_forbidden_overlap_is_rejected(
        self,
    ):
        with self.assertRaisesRegex(
            CausalSpecificationError,
            "both required and forbidden",
        ):
            DiscoveryConstraints(
                temporal_tiers=(
                    ("early_node",),
                    ("late_node",),
                ),
                required_edges=(
                    (
                        "early_node",
                        "late_node",
                    ),
                ),
                forbidden_edges=(
                    (
                        "early_node",
                        "late_node",
                    ),
                ),
                bootstrap_rounds=10,
            )

    def test_invalid_rows_fail_closed(self):
        rows = observed_rows()

        with self.subTest("too few rows"):
            with self.assertRaisesRegex(
                CausalSpecificationError,
                "at least 30",
            ):
                ConstrainedDiscoveryEngine().propose(
                    rows=rows[:20],
                    constraints=constraints(),
                    graph_id=(
                        "cgraph_short_data_0001"
                    ),
                    evidence_source=(
                        EvidenceSource.OBSERVED_UNADJUSTED
                    ),
                    bootstrap_seed=1,
                )

        with self.subTest("missing field"):
            malformed = [
                dict(row)
                for row in rows
            ]
            malformed[10].pop(
                "brand_trust"
            )

            with self.assertRaisesRegex(
                CausalSpecificationError,
                "exactly match",
            ):
                ConstrainedDiscoveryEngine().propose(
                    rows=malformed,
                    constraints=constraints(),
                    graph_id=(
                        "cgraph_bad_schema_0001"
                    ),
                    evidence_source=(
                        EvidenceSource.OBSERVED_UNADJUSTED
                    ),
                    bootstrap_seed=1,
                )

    def test_proposal_is_deterministic(self):
        first = proposal()
        second = proposal()

        self.assertEqual(
            first.proposal_digest,
            second.proposal_digest,
        )
        self.assertEqual(
            first.candidate_graph.graph_digest,
            second.candidate_graph.graph_digest,
        )

    def test_strong_tier_respecting_edges_are_selected(
        self,
    ):
        result = proposal()
        evidence = {
            (
                row.parent,
                row.child,
            ): row
            for row in result.edge_evidence
        }

        self.assertTrue(
            evidence[
                (
                    "ad_exposure",
                    "brand_trust",
                )
            ].selected
        )
        self.assertTrue(
            evidence[
                (
                    "brand_trust",
                    "family_approval",
                )
            ].selected
        )
        self.assertGreaterEqual(
            evidence[
                (
                    "ad_exposure",
                    "brand_trust",
                )
            ].selection_frequency,
            0.75,
        )

    def test_forbidden_edge_never_enters_candidate(
        self,
    ):
        result = proposal()
        graph_edges = {
            (
                parent,
                equation.node,
            )
            for equation
            in result.candidate_graph.equations
            for parent, _
            in equation.parent_weights
        }

        self.assertNotIn(
            (
                "ad_exposure",
                "purchase_intent",
            ),
            graph_edges,
        )

        evidence_edges = {
            (
                row.parent,
                row.child,
            )
            for row in result.edge_evidence
        }
        self.assertNotIn(
            (
                "ad_exposure",
                "purchase_intent",
            ),
            evidence_edges,
        )

    def test_required_edge_is_not_mislabelled_discovered(
        self,
    ):
        result = proposal()
        required = next(
            row
            for row in result.edge_evidence
            if (
                row.parent
                == "brand_trust"
                and row.child
                == "purchase_intent"
            )
        )

        self.assertTrue(required.selected)
        self.assertEqual(
            required.selection_basis,
            "REQUIRED_BY_DOMAIN_CONSTRAINT",
        )

    def test_candidate_graph_is_executable_as_scm(
        self,
    ):
        result = proposal()
        low = evaluate_do_mean(
            result.candidate_graph,
            {"ad_exposure": 0.0},
        )
        high = evaluate_do_mean(
            result.candidate_graph,
            {"ad_exposure": 1.0},
        )

        self.assertGreater(
            high["purchase_intent"],
            low["purchase_intent"],
        )

    def test_payload_blocks_causal_and_commercial_claims(
        self,
    ):
        result = proposal(
            source=EvidenceSource.SYNTHETIC
        )
        payload = result.to_payload()
        serialized = json.dumps(
            payload,
            sort_keys=True,
        )

        self.assertFalse(
            payload["causal_claim_allowed"]
        )
        self.assertEqual(
            payload["identification_status"],
            "NOT_IDENTIFIED_AS_CAUSAL",
        )
        self.assertEqual(
            payload["commercial_forecast_status"],
            "BLOCKED_PENDING_REAL_IDENTIFICATION",
        )
        self.assertTrue(
            payload["human_review_required"]
        )
        self.assertFalse(
            payload["raw_rows_retained"]
        )
        self.assertNotIn(
            '"rows"',
            serialized,
        )

    def test_candidate_integrates_with_sensitivity_engine(
        self,
    ):
        discovered = proposal().candidate_graph

        alternative = propose_graph_alternative(
            base_graph=discovered,
            graph_id=(
                "cgraph_remove_exposure_trust_0002"
            ),
            changes=(
                EdgeChange(
                    parent="ad_exposure",
                    child="brand_trust",
                    operation=EdgeOperation.REMOVE,
                ),
            ),
            assumption_note=(
                "Sensitivity case removing the "
                "selected exposure-to-trust edge."
            ),
        )

        analysis = CausalSensitivityEngine().analyze(
            question=CausalQuestion(
                question_id=(
                    "cq_discovery_sensitivity_0001"
                ),
                treatment="ad_exposure",
                outcome="purchase_intent",
                low_value=0.0,
                high_value=1.0,
            ),
            graphs=(
                discovered,
                alternative,
            ),
        )

        self.assertFalse(
            analysis["causal_claim_allowed"]
        )
        self.assertEqual(
            analysis["decision_use"],
            "SENSITIVITY_REVIEW_ONLY",
        )


if __name__ == "__main__":
    unittest.main()
