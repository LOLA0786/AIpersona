import base64
import copy
import unittest
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from src.math_stack.observed_evidence import (
    OutcomeEvidence,
)
from src.math_stack.prior_authorization import (
    PERMIT_SPEC,
    TRUST_SPEC,
    PriorAuthorizationError,
    PriorPermitVerifier,
    canonical_bytes,
    canonical_digest,
)
from src.math_stack.prior_learning import (
    MultiClientPriorLearner,
    PriorScope,
    PriorState,
)


NOW = datetime(
    2026,
    8,
    3,
    12,
    0,
    tzinfo=timezone.utc,
)
SCENARIO = "sha256:" + "a" * 64
SOURCE = "sha256:" + "b" * 64
PROTOCOL = "sha256:" + "c" * 64


def b64url(value):
    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


def make_proposal():
    scope = PriorScope(
        prior_key="india:food:completed_purchase",
        market="India",
        category="food",
        outcome_name="completed_purchase",
        scenario_digests=(SCENARIO,),
    )
    prior = PriorState(
        prior_id="prior_india_food_purchase",
        version=0,
        scope=scope,
        alpha=1.0,
        beta=9.0,
    )

    evidence = []
    for index, client_character in enumerate(
        ("a", "b", "c"),
        start=1,
    ):
        evidence.append(
            OutcomeEvidence.from_dict(
                {
                    "evidence_id": (
                        f"ev_auth_{index:04d}"
                    ),
                    "client_scope_id": (
                        "client:"
                        + client_character * 32
                    ),
                    "scenario_digest": SCENARIO,
                    "cell_id": "A",
                    "outcome_name": (
                        "completed_purchase"
                    ),
                    "successes": 35 + index * 5,
                    "trials": 500,
                    "design": "randomized_pilot",
                    "collected_at": (
                        "2026-08-03T11:00:00Z"
                    ),
                    "source_digest": SOURCE,
                    "randomization_digest": (
                        PROTOCOL
                    ),
                }
            )
        )

    return MultiClientPriorLearner().propose(
        prior,
        evidence,
    )


def make_authority():
    private_key = Ed25519PrivateKey.generate()
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    trust_bundle = {
        "trust_spec": TRUST_SPEC,
        "keys": [
            {
                "key_id": "key_prior_authority_01",
                "algorithm": "Ed25519",
                "public_key_b64url": b64url(
                    public_bytes
                ),
                "status": "ACTIVE",
            }
        ],
    }
    return private_key, trust_bundle


def make_envelope(
    proposal,
    private_key,
    trust_bundle,
    **overrides,
):
    payload = {
        "permit_spec": PERMIT_SPEC,
        "permit_id": "permit_prior_update_0001",
        "decision": "ALLOW",
        "issued_at": NOW.isoformat(),
        "expires_at": (
            NOW + timedelta(minutes=5)
        ).isoformat(),
        "signer_key_id": "key_prior_authority_01",
        "trust_bundle_digest": canonical_digest(
            trust_bundle
        ),
        "prior_id": proposal["prior_id"],
        "from_version": proposal["from_version"],
        "from_state_digest": proposal[
            "from_state_digest"
        ],
        "proposal_digest": proposal[
            "proposal_digest"
        ],
        "proposed_state_digest": proposal[
            "proposed_state"
        ]["state_digest"],
        "fidelity_policy_digest": proposal[
            "fidelity_policy_digest"
        ],
        "evidence_digests": sorted(
            proposal["included_evidence_digests"]
        ),
    }
    payload.update(overrides)
    signature = private_key.sign(
        canonical_bytes(payload)
    )
    return {
        "payload": payload,
        "signature": b64url(signature),
    }


class PriorAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.proposal = make_proposal()
        (
            self.private_key,
            self.trust_bundle,
        ) = make_authority()
        self.envelope = make_envelope(
            self.proposal,
            self.private_key,
            self.trust_bundle,
        )
        self.verifier = PriorPermitVerifier()

    def test_valid_permit_verifies_without_mutation(self):
        result = self.verifier.verify(
            self.envelope,
            self.proposal,
            self.trust_bundle,
            now=NOW,
        )

        self.assertEqual(
            result["verdict"],
            "VERIFIED_ALLOW",
        )
        self.assertFalse(
            result["single_use_consumed"]
        )
        self.assertFalse(result["mutation_applied"])
        self.assertEqual(
            result["execution_authority"],
            "PRIOR_STATE_MUTATION_ONLY",
        )

    def test_tampered_proposal_binding_is_rejected(self):
        tampered = copy.deepcopy(self.envelope)
        tampered["payload"]["proposal_digest"] = (
            "sha256:" + "f" * 64
        )
        tampered["signature"] = b64url(
            self.private_key.sign(
                canonical_bytes(
                    tampered["payload"]
                )
            )
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "does not bind proposal field",
        ):
            self.verifier.verify(
                tampered,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )

    def test_signature_tampering_is_rejected(self):
        tampered = copy.deepcopy(self.envelope)
        signature = bytearray(
            base64.urlsafe_b64decode(
                tampered["signature"] + "=="
            )
        )
        signature[0] ^= 1
        tampered["signature"] = b64url(
            bytes(signature)
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "signature verification failed",
        ):
            self.verifier.verify(
                tampered,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )

    def test_expired_permit_is_rejected(self):
        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "expired",
        ):
            self.verifier.verify(
                self.envelope,
                self.proposal,
                self.trust_bundle,
                now=NOW + timedelta(hours=1),
            )

    def test_review_decision_cannot_authorize(self):
        envelope = make_envelope(
            self.proposal,
            self.private_key,
            self.trust_bundle,
            decision="REVIEW",
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "only an ALLOW permit",
        ):
            self.verifier.verify(
                envelope,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )

    def test_untrusted_signer_is_rejected(self):
        envelope = make_envelope(
            self.proposal,
            self.private_key,
            self.trust_bundle,
            signer_key_id="key_unknown_authority",
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "not trusted",
        ):
            self.verifier.verify(
                envelope,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )

    def test_trust_bundle_substitution_is_rejected(self):
        _, substituted_bundle = make_authority()

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "does not bind the supplied trust bundle",
        ):
            self.verifier.verify(
                self.envelope,
                self.proposal,
                substituted_bundle,
                now=NOW,
            )

    def test_excessive_permit_ttl_is_rejected(self):
        envelope = make_envelope(
            self.proposal,
            self.private_key,
            self.trust_bundle,
            expires_at=(
                NOW + timedelta(hours=2)
            ).isoformat(),
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "TTL exceeds",
        ):
            self.verifier.verify(
                envelope,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )

    def test_credential_shaped_extra_field_is_rejected(self):
        envelope = make_envelope(
            self.proposal,
            self.private_key,
            self.trust_bundle,
            api_key="must-not-enter-permit",
        )

        with self.assertRaisesRegex(
            PriorAuthorizationError,
            "unknown permit payload fields: api_key",
        ):
            self.verifier.verify(
                envelope,
                self.proposal,
                self.trust_bundle,
                now=NOW,
            )


if __name__ == "__main__":
    unittest.main()
