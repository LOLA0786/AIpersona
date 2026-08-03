import unittest

from src.math_stack.causal_sensitivity import (
    CausalGraph,
    CausalQuestion,
    CausalSensitivityEngine,
    CausalSpecificationError,
    EdgeChange,
    EdgeOperation,
    GraphOrigin,
    StructuralEquation,
    evaluate_do_mean,
    propose_graph_alternative,
)


def base_graph(
    *,
    graph_id="cgraph_india_purchase_base",
    origin=GraphOrigin.DOMAIN_DECLARED,
):
    return CausalGraph(
        graph_id=graph_id,
        version=1,
        nodes=(
            "ad_exposure",
            "brand_trust",
            "family_approval",
            "purchase_intent",
        ),
        equations=(
            StructuralEquation(
                node="ad_exposure",
                intercept=0.0,
            ),
            StructuralEquation(
                node="brand_trust",
                intercept=0.0,
                parent_weights=(
                    ("ad_exposure", 0.6),
                ),
            ),
            StructuralEquation(
                node="family_approval",
                intercept=0.0,
                parent_weights=(
                    ("brand_trust", 0.4),
                ),
            ),
            StructuralEquation(
                node="purchase_intent",
                intercept=0.0,
                parent_weights=(
                    ("brand_trust", 0.5),
                    ("family_approval", 0.3),
                ),
            ),
        ),
        origin=origin,
        assumption_notes=(
            "Synthetic structural assumptions for sensitivity only.",
        ),
    )


def purchase_question():
    return CausalQuestion(
        question_id="cq_ad_to_purchase_0001",
        treatment="ad_exposure",
        outcome="purchase_intent",
        low_value=0.0,
        high_value=1.0,
    )


class CausalSensitivityTests(unittest.TestCase):
    def test_graph_digest_is_deterministic(self):
        first = base_graph()
        second = base_graph()

        self.assertEqual(
            first.graph_digest,
            second.graph_digest,
        )

    def test_cycle_is_rejected(self):
        with self.assertRaisesRegex(
            CausalSpecificationError,
            "directed cycle",
        ):
            CausalGraph(
                graph_id="cgraph_cycle_test_0001",
                version=1,
                nodes=(
                    "node_alpha",
                    "node_beta",
                ),
                equations=(
                    StructuralEquation(
                        node="node_alpha",
                        intercept=0.0,
                        parent_weights=(
                            ("node_beta", 1.0),
                        ),
                    ),
                    StructuralEquation(
                        node="node_beta",
                        intercept=0.0,
                        parent_weights=(
                            ("node_alpha", 1.0),
                        ),
                    ),
                ),
                origin=(
                    GraphOrigin.DOMAIN_DECLARED
                ),
                assumption_notes=(
                    "Cycle rejection test.",
                ),
            )

    def test_unknown_parent_is_rejected(self):
        with self.assertRaisesRegex(
            CausalSpecificationError,
            "unknown parent",
        ):
            CausalGraph(
                graph_id="cgraph_unknown_parent_0001",
                version=1,
                nodes=(
                    "known_node",
                    "outcome_node",
                ),
                equations=(
                    StructuralEquation(
                        node="known_node",
                        intercept=0.0,
                    ),
                    StructuralEquation(
                        node="outcome_node",
                        intercept=0.0,
                        parent_weights=(
                            ("missing_node", 1.0),
                        ),
                    ),
                ),
                origin=(
                    GraphOrigin.DOMAIN_DECLARED
                ),
                assumption_notes=(
                    "Unknown-parent rejection test.",
                ),
            )

    def test_do_operator_recovers_declared_total_effect(
        self,
    ):
        graph = base_graph()

        low = evaluate_do_mean(
            graph,
            {"ad_exposure": 0.0},
        )
        high = evaluate_do_mean(
            graph,
            {"ad_exposure": 1.0},
        )

        # 0.6*0.5 + 0.6*0.4*0.3 = 0.372
        self.assertAlmostEqual(
            high["purchase_intent"]
            - low["purchase_intent"],
            0.372,
            places=12,
        )

    def test_alternative_is_immutable_and_digest_bound(
        self,
    ):
        original = base_graph()
        original_digest = original.graph_digest

        alternative = propose_graph_alternative(
            base_graph=original,
            graph_id=(
                "cgraph_remove_family_path_0002"
            ),
            changes=(
                EdgeChange(
                    parent="family_approval",
                    child="purchase_intent",
                    operation=EdgeOperation.REMOVE,
                ),
            ),
            assumption_note=(
                "Test sensitivity without the "
                "family-approval outcome edge."
            ),
        )

        self.assertEqual(
            original.graph_digest,
            original_digest,
        )
        self.assertEqual(
            alternative.previous_graph_digest,
            original_digest,
        )
        self.assertEqual(
            alternative.origin,
            GraphOrigin.CONSTRAINED_CANDIDATE,
        )

        response = evaluate_do_mean(
            alternative,
            {"ad_exposure": 1.0},
        )
        self.assertAlmostEqual(
            response["purchase_intent"],
            0.3,
            places=12,
        )

    def test_no_op_alternative_is_rejected(self):
        original = base_graph()

        with self.assertRaisesRegex(
            CausalSpecificationError,
            "no-op",
        ):
            propose_graph_alternative(
                base_graph=original,
                graph_id=(
                    "cgraph_noop_candidate_0002"
                ),
                changes=(
                    EdgeChange(
                        parent="ad_exposure",
                        child="brand_trust",
                        operation=(
                            EdgeOperation.UPSERT
                        ),
                        weight=0.6,
                    ),
                ),
                assumption_note=(
                    "Intentional no-op test."
                ),
            )

    def test_positive_sign_stability_is_reported(
        self,
    ):
        original = base_graph()
        alternative = propose_graph_alternative(
            base_graph=original,
            graph_id=(
                "cgraph_positive_candidate_0002"
            ),
            changes=(
                EdgeChange(
                    parent="family_approval",
                    child="purchase_intent",
                    operation=EdgeOperation.REMOVE,
                ),
            ),
            assumption_note=(
                "Remove one positive mediated path."
            ),
        )

        result = CausalSensitivityEngine().analyze(
            question=purchase_question(),
            graphs=(
                original,
                alternative,
            ),
        )

        self.assertEqual(
            result["robustness"],
            "POSITIVE_SIGN_STABLE",
        )
        self.assertAlmostEqual(
            result[
                "per_unit_effect_interval"
            ]["minimum"],
            0.3,
            places=12,
        )
        self.assertAlmostEqual(
            result[
                "per_unit_effect_interval"
            ]["maximum"],
            0.372,
            places=12,
        )
        self.assertFalse(
            result["causal_claim_allowed"]
        )

    def test_sign_instability_fails_closed(self):
        original = base_graph()
        negative = propose_graph_alternative(
            base_graph=original,
            graph_id=(
                "cgraph_negative_candidate_0002"
            ),
            changes=(
                EdgeChange(
                    parent="ad_exposure",
                    child="brand_trust",
                    operation=EdgeOperation.UPSERT,
                    weight=-0.6,
                ),
            ),
            assumption_note=(
                "Reverse the uncertain exposure-to-trust edge."
            ),
        )

        result = CausalSensitivityEngine().analyze(
            question=purchase_question(),
            graphs=(
                original,
                negative,
            ),
        )

        self.assertEqual(
            result["robustness"],
            "SIGN_OR_NULL_UNSTABLE",
        )
        self.assertEqual(
            result["commercial_forecast_status"],
            "BLOCKED_PENDING_REAL_IDENTIFICATION",
        )
        self.assertTrue(
            result["human_review_required"]
        )

    def test_model_proposed_graph_has_no_authority(
        self,
    ):
        declared = base_graph()
        model_proposed = base_graph(
            graph_id="cgraph_model_proposal_0001",
            origin=GraphOrigin.MODEL_PROPOSED,
        )

        result = CausalSensitivityEngine().analyze(
            question=purchase_question(),
            graphs=(
                declared,
                model_proposed,
            ),
        )

        self.assertEqual(
            result["model_proposed_graph_count"],
            1,
        )
        self.assertFalse(
            result[
                "model_proposals_have_authority"
            ]
        )
        self.assertEqual(
            result[
                "privatevault_authorization_status"
            ],
            "NOT_EVALUATED",
        )
        self.assertFalse(
            result["causal_claim_allowed"]
        )

    def test_different_node_universes_are_rejected(
        self,
    ):
        original = base_graph()
        expanded = CausalGraph(
            graph_id=(
                "cgraph_expanded_nodes_0001"
            ),
            version=1,
            nodes=(
                "ad_exposure",
                "brand_trust",
                "family_approval",
                "purchase_intent",
                "regional_norm",
            ),
            equations=(
                *original.equations,
                StructuralEquation(
                    node="regional_norm",
                    intercept=0.0,
                ),
            ),
            origin=GraphOrigin.DOMAIN_DECLARED,
            assumption_notes=(
                "Expanded-node test graph.",
            ),
        )

        with self.assertRaisesRegex(
            CausalSpecificationError,
            "same node universe",
        ):
            CausalSensitivityEngine().analyze(
                question=purchase_question(),
                graphs=(
                    original,
                    expanded,
                ),
            )


if __name__ == "__main__":
    unittest.main()
