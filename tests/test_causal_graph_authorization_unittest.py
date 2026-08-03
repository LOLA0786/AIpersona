import base64
import copy
import sys
import unittest
from datetime import (
    datetime,
    timedelta,
    timezone,
)
from pathlib import Path

from cryptography.hazmat.primitives import (
    serialization,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent),
)

from test_constrained_causal_discovery_unittest import (
    proposal,
)

from src.math_stack.causal_graph_authorization import (
    GRAPH_PERMIT_SPEC,
    GRAPH_TRUST_SPEC,
    REGISTER_ACTION,
    CausalGraphAuthorizationError,
    CausalGraphPermitVerifier,
)
from src.math_stack.prior_authorization import (
    canonical_bytes,
    canonical_digest,
)


def b64url(value):
    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


class CausalGraphAuthorizationTests(
    unittest.TestCase
):
    @classmethod
    def setUpClass(cls):
        cls.proposal = proposal()

    def setUp(self):
        self.now = datetime(
            2026,
            8,
            3,
            8,
            0,
            tzinfo=timezone.utc,
        )
        self.private_key = (
            Ed25519PrivateKey.generate()
        )
        public_bytes = (
            self.private_key.public_key()
            .public_bytes(
                encoding=(
                    serialization.Encoding.Raw
                ),
                format=(
                    serialization.PublicFormat.Raw
                ),
            )
        )
        self.key_id = (
            "key_causal_review_01"
        )
        self.trust_bundle = {
            "trust_spec": GRAPH_TRUST_SPEC,
            "bundle_id": (
                "trust_causal_review_0001"
            ),
            "keys": [
                {
                    "key_id": self.key_id,
                    "algorithm": "ED25519",
                    "public_key_b64url": (
                        b64url(public_bytes)
                    ),
                    "status": "ACTIVE",
                    "allowed_actions": [
                        REGISTER_ACTION,
                    ],
                }
            ],
        }

    def payload(self):
        graph = (
            self.proposal.candidate_graph
        )
        return {
            "permit_spec": GRAPH_PERMIT_SPEC,
            "permit_id": (
                "permit_causal_graph_0001"
            ),
            "decision": "ALLOW",
            "action": REGISTER_ACTION,
            "proposal_digest": (
                self.proposal.proposal_digest
            ),
            "candidate_graph_digest": (
                graph.graph_digest
            ),
            "graph_id": graph.graph_id,
            "graph_version": graph.version,
            "dataset_digest": (
                self.proposal.dataset_digest
            ),
            "constraints_digest": (
                self.proposal.constraints_digest
            ),
            "evidence_source": (
                self.proposal.evidence_source.value
            ),
            "policy_digest": canonical_digest(
                {
                    "policy": (
                        "causal-review-registration"
                    ),
                    "version": 1,
                }
            ),
            "trust_bundle_digest": (
                canonical_digest(
                    self.trust_bundle
                )
            ),
            "signing_key_id": self.key_id,
            "issued_at": (
                self.now
                - timedelta(minutes=1)
            ).isoformat(),
            "expires_at": (
                self.now
                + timedelta(minutes=5)
            ).isoformat(),
        }

    def envelope(self, payload=None):
        selected_payload = (
            payload
            if payload is not None
            else self.payload()
        )
        signature = self.private_key.sign(
            canonical_bytes(
                selected_payload
            )
        )
        return {
            "payload": selected_payload,
            "signature_b64url": (
                b64url(signature)
            ),
        }

    def verify(self, envelope=None, trust=None):
        return CausalGraphPermitVerifier().verify(
            envelope=(
                envelope
                if envelope is not None
                else self.envelope()
            ),
            proposal=self.proposal,
            trust_bundle=(
                trust
                if trust is not None
                else self.trust_bundle
            ),
            now=self.now,
        )

    def test_valid_registration_permit_has_no_claim_authority(
        self,
    ):
        receipt = self.verify()

        self.assertEqual(
            receipt["verification_status"],
            "VERIFIED",
        )
        self.assertEqual(
            receipt["registration_scope"],
            "SENSITIVITY_REVIEW_ONLY",
        )
        self.assertFalse(
            receipt["causal_claim_authorized"]
        )
        self.assertFalse(
            receipt[
                "commercial_forecast_authorized"
            ]
        )
        self.assertFalse(
            receipt["production_use_authorized"]
        )
        self.assertFalse(
            receipt["single_use_consumed"]
        )
        self.assertFalse(
            receipt["mutation_applied"]
        )

    def test_signature_tampering_is_rejected(self):
        envelope = self.envelope()
        signature = envelope[
            "signature_b64url"
        ]
        envelope["signature_b64url"] = (
            ("A" if signature[0] != "A" else "B")
            + signature[1:]
        )

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "signature verification failed",
        ):
            self.verify(envelope=envelope)

    def test_proposal_binding_tampering_is_rejected(
        self,
    ):
        payload = self.payload()
        payload["dataset_digest"] = (
            canonical_digest(
                {"different": "dataset"}
            )
        )

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "dataset_digest binding mismatch",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )

    def test_trust_bundle_substitution_is_rejected(
        self,
    ):
        substituted = copy.deepcopy(
            self.trust_bundle
        )
        substituted["bundle_id"] = (
            "trust_substituted_bundle_0002"
        )

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "trust bundle substitution",
        ):
            self.verify(trust=substituted)

    def test_expired_permit_is_rejected(self):
        payload = self.payload()
        payload["expires_at"] = (
            self.now
            - timedelta(seconds=1)
        ).isoformat()

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "expired",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )

    def test_excessive_ttl_is_rejected(self):
        payload = self.payload()
        issued_at = (
            self.now
            - timedelta(minutes=1)
        )
        payload["issued_at"] = (
            issued_at.isoformat()
        )
        payload["expires_at"] = (
            issued_at
            + timedelta(minutes=16)
        ).isoformat()

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "TTL exceeds",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )

    def test_review_decision_cannot_authorize(
        self,
    ):
        payload = self.payload()
        payload["decision"] = "REVIEW"

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "only an ALLOW",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )

    def test_causal_claim_action_is_forbidden(
        self,
    ):
        payload = self.payload()
        payload["action"] = (
            "AUTHORIZE_CAUSAL_CLAIM"
        )

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "cannot authorize causal",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )

    def test_credential_shaped_extra_field_is_rejected(
        self,
    ):
        payload = self.payload()
        payload["api_key"] = (
            "must-never-enter-permit"
        )

        with self.assertRaisesRegex(
            CausalGraphAuthorizationError,
            "credential-shaped field",
        ):
            self.verify(
                envelope=self.envelope(payload)
            )


if __name__ == "__main__":
    unittest.main()
