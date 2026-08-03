import unittest

from src.math_stack.observed_evidence import (
    OutcomeEvidence,
)
from src.math_stack.prior_learning import (
    MultiClientPriorLearner,
    PriorLearningError,
    PriorScope,
    PriorState,
)


SCENARIO_A = "sha256:" + "a" * 64
SOURCE_DIGEST = "sha256:" + "b" * 64
PROTOCOL_DIGEST = "sha256:" + "c" * 64


def make_scope():
    return PriorScope(
        prior_key="india:food:completed_purchase",
        market="India",
        category="food",
        outcome_name="completed_purchase",
        scenario_digests=(SCENARIO_A,),
    )


def make_prior():
    return PriorState(
        prior_id="prior_india_food_purchase",
        version=0,
        scope=make_scope(),
        alpha=1.0,
        beta=9.0,
    )


def make_evidence(
    suffix,
    client_character,
    successes,
    trials,
    *,
    design="randomized_pilot",
    scenario_digest=SCENARIO_A,
):
    payload = {
        "evidence_id": f"ev_client_{suffix:04d}",
        "client_scope_id": (
            "client:" + client_character * 32
        ),
        "scenario_digest": scenario_digest,
        "cell_id": "A",
        "outcome_name": "completed_purchase",
        "successes": successes,
        "trials": trials,
        "design": design,
        "collected_at": "2026-08-03T11:00:00Z",
        "source_digest": SOURCE_DIGEST,
        "stratum": {
            "city_tier": "tier_1",
        },
    }

    if design in {
        "randomized_pilot",
        "sequential_randomized",
    }:
        payload["randomization_digest"] = (
            PROTOCOL_DIGEST
        )
    elif design == "observational_adjusted":
        payload["adjustment_digest"] = (
            PROTOCOL_DIGEST
        )

    return OutcomeEvidence.from_dict(payload)


class PriorLearningTests(unittest.TestCase):
    def test_two_clients_are_insufficient(self):
        learner = MultiClientPriorLearner(
            minimum_clients=3
        )
        result = learner.propose(
            make_prior(),
            [
                make_evidence(1, "a", 40, 500),
                make_evidence(2, "b", 50, 500),
            ],
        )

        self.assertEqual(
            result["status"],
            "INSUFFICIENT_CLIENT_DIVERSITY",
        )
        self.assertIsNone(result["proposed_state"])
        self.assertFalse(result["mutation_applied"])

    def test_three_clients_create_reviewable_proposal(self):
        prior = make_prior()
        result = MultiClientPriorLearner().propose(
            prior,
            [
                make_evidence(1, "a", 40, 500),
                make_evidence(2, "b", 55, 500),
                make_evidence(3, "c", 65, 500),
            ],
        )

        self.assertEqual(
            result["status"],
            "READY_FOR_PRIVATEVAULT_REVIEW",
        )
        self.assertEqual(
            result["proposed_state"]["version"],
            1,
        )
        self.assertEqual(
            result["proposed_state"][
                "previous_state_digest"
            ],
            prior.state_digest,
        )
        self.assertEqual(
            result["privatevault_action_intent"][
                "execution_authority"
            ],
            "NONE",
        )
        self.assertFalse(result["mutation_applied"])

    def test_sequential_evidence_has_lower_effective_trials(self):
        result = MultiClientPriorLearner().propose(
            make_prior(),
            [
                make_evidence(
                    1,
                    "a",
                    40,
                    100,
                    design="sequential_randomized",
                ),
                make_evidence(2, "b", 40, 100),
                make_evidence(3, "c", 40, 100),
            ],
        )

        client_a = next(
            row
            for row in result["client_summaries"]
            if row["client_scope_id"]
            == "client:" + "a" * 32
        )
        client_b = next(
            row
            for row in result["client_summaries"]
            if row["client_scope_id"]
            == "client:" + "b" * 32
        )

        self.assertEqual(
            client_a["effective_trials"],
            85.0,
        )
        self.assertEqual(
            client_b["effective_trials"],
            100.0,
        )

    def test_weak_evidence_is_excluded(self):
        result = MultiClientPriorLearner().propose(
            make_prior(),
            [
                make_evidence(1, "a", 40, 500),
                make_evidence(2, "b", 50, 500),
                make_evidence(3, "c", 60, 500),
                make_evidence(
                    4,
                    "d",
                    90,
                    100,
                    design="synthetic",
                ),
                make_evidence(
                    5,
                    "e",
                    90,
                    100,
                    design="observational_unadjusted",
                ),
            ],
        )

        self.assertEqual(result["client_count"], 3)
        verdicts = {
            row["verdict"]
            for row in result["excluded_evidence"]
        }
        self.assertIn(
            "BLOCK_REAL_PRIOR_UPDATE",
            verdicts,
        )
        self.assertIn(
            "BLOCK_SHARED_PRIOR_UPDATE",
            verdicts,
        )

    def test_adjusted_observational_requires_separate_review(self):
        result = MultiClientPriorLearner().propose(
            make_prior(),
            [
                make_evidence(
                    1,
                    "a",
                    40,
                    500,
                    design="observational_adjusted",
                ),
                make_evidence(2, "b", 50, 500),
                make_evidence(3, "c", 60, 500),
            ],
        )

        self.assertEqual(result["client_count"], 2)
        self.assertEqual(
            result["excluded_evidence"][0]["verdict"],
            "REQUIRE_CAUSAL_AND_HUMAN_REVIEW",
        )

    def test_client_cap_prevents_single_client_dominance(self):
        learner = MultiClientPriorLearner(
            max_effective_trials_per_client=100.0,
        )
        result = learner.propose(
            make_prior(),
            [
                make_evidence(1, "a", 5000, 10000),
                make_evidence(2, "b", 40, 100),
                make_evidence(3, "c", 50, 100),
            ],
        )

        client_a = next(
            row
            for row in result["client_summaries"]
            if row["client_scope_id"]
            == "client:" + "a" * 32
        )

        self.assertTrue(
            client_a["client_cap_applied"]
        )
        self.assertEqual(
            client_a["effective_trials"],
            100.0,
        )

    def test_out_of_scope_scenario_is_rejected(self):
        out_of_scope = "sha256:" + "f" * 64

        with self.assertRaisesRegex(
            PriorLearningError,
            "outside the governed prior scope",
        ):
            MultiClientPriorLearner().propose(
                make_prior(),
                [
                    make_evidence(
                        1,
                        "a",
                        40,
                        500,
                        scenario_digest=out_of_scope,
                    )
                ],
            )

    def test_proposal_is_deterministic(self):
        learner = MultiClientPriorLearner()
        prior = make_prior()
        evidence = [
            make_evidence(1, "a", 40, 500),
            make_evidence(2, "b", 55, 500),
            make_evidence(3, "c", 65, 500),
        ]

        first = learner.propose(prior, evidence)
        second = learner.propose(
            prior,
            list(reversed(evidence)),
        )

        self.assertEqual(
            first["proposal_digest"],
            second["proposal_digest"],
        )
        self.assertEqual(
            first["proposed_state"],
            second["proposed_state"],
        )

    def test_original_prior_is_never_mutated(self):
        prior = make_prior()
        original_digest = prior.state_digest

        MultiClientPriorLearner().propose(
            prior,
            [
                make_evidence(1, "a", 40, 500),
                make_evidence(2, "b", 55, 500),
                make_evidence(3, "c", 65, 500),
            ],
        )

        self.assertEqual(prior.version, 0)
        self.assertEqual(
            prior.state_digest,
            original_digest,
        )


if __name__ == "__main__":
    unittest.main()
