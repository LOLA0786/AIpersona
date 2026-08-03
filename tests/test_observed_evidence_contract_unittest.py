import unittest

from src.math_stack.observed_evidence import (
    DEFAULT_FIDELITY_POLICY,
    EvidenceContractError,
    EvidenceDesign,
    EvidenceVerdict,
    OutcomeEvidence,
)


DIGEST_A = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64
DIGEST_C = "sha256:" + "c" * 64


def evidence_payload(**overrides):
    payload = {
        "evidence_id": "ev_pilot_000001",
        "client_scope_id": "client:" + "d" * 32,
        "scenario_digest": DIGEST_A,
        "cell_id": "A",
        "outcome_name": "completed_purchase",
        "successes": 42,
        "trials": 500,
        "design": "randomized_pilot",
        "collected_at": "2026-08-03T10:30:00Z",
        "source_digest": DIGEST_B,
        "randomization_digest": DIGEST_C,
        "stratum": {
            "state": "Maharashtra",
            "city_tier": "tier_1",
            "primary_language": "mr",
        },
    }
    payload.update(overrides)
    return payload


class ObservedEvidenceContractTests(unittest.TestCase):
    def test_randomized_evidence_is_eligible_but_not_authorized(self):
        evidence = OutcomeEvidence.from_dict(evidence_payload())

        self.assertEqual(
            evidence.verdict(),
            EvidenceVerdict.ELIGIBLE_PENDING_PRIVATEVAULT,
        )

        effective = evidence.effective_counts()
        self.assertEqual(effective["fidelity_weight"], 1.0)
        self.assertEqual(effective["effective_successes"], 42.0)
        self.assertFalse(effective["authorization_granted"])

    def test_sequential_randomized_is_downweighted(self):
        payload = evidence_payload(
            design="sequential_randomized",
        )
        evidence = OutcomeEvidence.from_dict(payload)

        self.assertEqual(
            evidence.effective_counts()["fidelity_weight"],
            0.85,
        )

    def test_adjusted_observational_requires_review(self):
        payload = evidence_payload(
            design="observational_adjusted",
            randomization_digest=None,
            adjustment_digest=DIGEST_C,
        )
        evidence = OutcomeEvidence.from_dict(payload)

        self.assertEqual(
            evidence.verdict(),
            EvidenceVerdict.REQUIRE_CAUSAL_AND_HUMAN_REVIEW,
        )
        self.assertEqual(
            evidence.effective_counts()["fidelity_weight"],
            0.45,
        )

    def test_unadjusted_observational_cannot_update_shared_prior(self):
        payload = evidence_payload(
            design="observational_unadjusted",
            randomization_digest=None,
        )
        evidence = OutcomeEvidence.from_dict(payload)

        self.assertEqual(
            evidence.verdict(),
            EvidenceVerdict.BLOCK_SHARED_PRIOR_UPDATE,
        )

    def test_synthetic_evidence_cannot_update_real_prior(self):
        payload = evidence_payload(
            design="synthetic",
            randomization_digest=None,
        )
        evidence = OutcomeEvidence.from_dict(payload)

        self.assertEqual(
            evidence.verdict(),
            EvidenceVerdict.BLOCK_REAL_PRIOR_UPDATE,
        )
        self.assertEqual(
            evidence.effective_counts()["effective_trials"],
            0.0,
        )

    def test_randomized_design_requires_randomization_digest(self):
        payload = evidence_payload(
            randomization_digest=None,
        )

        with self.assertRaisesRegex(
            EvidenceContractError,
            "requires randomization_digest",
        ):
            OutcomeEvidence.from_dict(payload)

    def test_plaintext_client_identity_is_rejected(self):
        payload = evidence_payload(
            client_scope_id="client:open-coconut",
        )

        with self.assertRaisesRegex(
            EvidenceContractError,
            "pseudonymous",
        ):
            OutcomeEvidence.from_dict(payload)

    def test_unknown_or_secret_shaped_fields_are_rejected(self):
        payload = evidence_payload(
            api_key="must-never-enter-evidence",
        )

        with self.assertRaisesRegex(
            EvidenceContractError,
            "unknown evidence fields: api_key",
        ):
            OutcomeEvidence.from_dict(payload)

    def test_unknown_stratum_dimension_is_rejected(self):
        payload = evidence_payload(
            stratum={"phone_number": "not-allowed"},
        )

        with self.assertRaisesRegex(
            EvidenceContractError,
            "unsupported stratum dimensions",
        ):
            OutcomeEvidence.from_dict(payload)

    def test_evidence_and_policy_digests_are_deterministic(self):
        first = OutcomeEvidence.from_dict(evidence_payload())
        second = OutcomeEvidence.from_dict(evidence_payload())

        self.assertEqual(
            first.evidence_digest,
            second.evidence_digest,
        )
        self.assertEqual(
            DEFAULT_FIDELITY_POLICY.policy_digest,
            DEFAULT_FIDELITY_POLICY.policy_digest,
        )


if __name__ == "__main__":
    unittest.main()
