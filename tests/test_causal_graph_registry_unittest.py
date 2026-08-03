import base64
import copy
import json
import sys
import tempfile
import unittest
from dataclasses import replace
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
)
from src.math_stack.causal_graph_registry import (
    GraphAlreadyRegistered,
    GraphPermitAlreadyConsumed,
    GraphRegistryVerificationError,
    SQLiteCausalGraphRegistry,
)
from src.math_stack.prior_authorization import (
    canonical_bytes,
    canonical_digest,
)


def b64url(value):
    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


class RegistryFixture:
    def __init__(self, test_case):
        self.test_case = test_case
        self.now = datetime(
            2026,
            8,
            3,
            9,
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
            "key_causal_registry_01"
        )
        self.trust_bundle = {
            "trust_spec": GRAPH_TRUST_SPEC,
            "bundle_id": (
                "trust_causal_registry_0001"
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
        self.policy_digest = canonical_digest(
            {
                "policy": (
                    "causal-registry"
                ),
                "version": 1,
            }
        )

    def envelope(
        self,
        selected_proposal,
        permit_id,
    ):
        graph = (
            selected_proposal.candidate_graph
        )
        payload = {
            "permit_spec": GRAPH_PERMIT_SPEC,
            "permit_id": permit_id,
            "decision": "ALLOW",
            "action": REGISTER_ACTION,
            "proposal_digest": (
                selected_proposal.proposal_digest
            ),
            "candidate_graph_digest": (
                graph.graph_digest
            ),
            "graph_id": graph.graph_id,
            "graph_version": graph.version,
            "dataset_digest": (
                selected_proposal.dataset_digest
            ),
            "constraints_digest": (
                selected_proposal.constraints_digest
            ),
            "evidence_source": (
                selected_proposal.evidence_source.value
            ),
            "policy_digest": (
                self.policy_digest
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
        signature = self.private_key.sign(
            canonical_bytes(payload)
        )
        return {
            "payload": payload,
            "signature_b64url": (
                b64url(signature)
            ),
        }


class CausalGraphRegistryTests(
    unittest.TestCase
):
    @classmethod
    def setUpClass(cls):
        cls.first_proposal = proposal()
        second_graph = replace(
            cls.first_proposal.candidate_graph,
            graph_id=(
                "cgraph_constrained_purchase_0002"
            ),
        )
        cls.second_proposal = replace(
            cls.first_proposal,
            candidate_graph=second_graph,
            bootstrap_seed=42018,
        )

    def setUp(self):
        self.temporary_directory = (
            tempfile.TemporaryDirectory()
        )
        self.addCleanup(
            self.temporary_directory.cleanup
        )
        self.store = SQLiteCausalGraphRegistry(
            Path(
                self.temporary_directory.name
            )
            / "causal_registry.sqlite3"
        )
        self.fixture = RegistryFixture(self)

    def register(
        self,
        selected_proposal=None,
        permit_id=(
            "permit_graph_registry_0001"
        ),
        envelope=None,
    ):
        selected = (
            selected_proposal
            or self.first_proposal
        )
        selected_envelope = (
            envelope
            or self.fixture.envelope(
                selected,
                permit_id,
            )
        )

        return self.store.register_authorized_graph(
            envelope=selected_envelope,
            proposal=selected,
            trust_bundle=(
                self.fixture.trust_bundle
            ),
            now=self.fixture.now,
        )

    def counts(self):
        with self.store._connect() as connection:
            graph_count = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM registered_causal_graphs
                """
            ).fetchone()["count"]
            permit_count = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM causal_graph_permit_consumptions
                """
            ).fetchone()["count"]

        return (
            int(graph_count),
            int(permit_count),
        )

    def verification_inputs(self, *proposals):
        selected = (
            proposals
            if proposals
            else (self.first_proposal,)
        )
        return {
            "proposals_by_digest": {
                item.proposal_digest: item
                for item in selected
            },
            "trust_bundles_by_digest": {
                canonical_digest(
                    self.fixture.trust_bundle
                ): self.fixture.trust_bundle
            },
        }

    def test_valid_registration_is_atomic_and_narrow(
        self,
    ):
        result = self.register()

        self.assertEqual(
            self.counts(),
            (1, 1),
        )
        self.assertTrue(
            result["closure"][
                "single_use_consumed"
            ]
        )
        self.assertTrue(
            result["closure"][
                "mutation_applied"
            ]
        )
        self.assertEqual(
            result["closure"][
                "mutation_scope"
            ],
            "SENSITIVITY_REVIEW_REGISTRY_ONLY",
        )
        self.assertFalse(
            result["closure"][
                "causal_claim_authorized"
            ]
        )

    def test_invalid_signature_leaves_state_unchanged(
        self,
    ):
        envelope = self.fixture.envelope(
            self.first_proposal,
            "permit_invalid_signature_0001",
        )
        signature = envelope[
            "signature_b64url"
        ]
        envelope["signature_b64url"] = (
            ("A" if signature[0] != "A" else "B")
            + signature[1:]
        )

        with self.assertRaises(Exception):
            self.register(
                permit_id=(
                    "permit_invalid_signature_0001"
                ),
                envelope=envelope,
            )

        self.assertEqual(
            self.counts(),
            (0, 0),
        )

    def test_permit_is_single_use(self):
        envelope = self.fixture.envelope(
            self.first_proposal,
            "permit_single_use_graph_0001",
        )
        self.register(envelope=envelope)

        with self.assertRaises(
            GraphPermitAlreadyConsumed
        ):
            self.register(envelope=envelope)

        self.assertEqual(
            self.counts(),
            (1, 1),
        )

    def test_duplicate_graph_does_not_consume_second_permit(
        self,
    ):
        self.register(
            permit_id=(
                "permit_original_graph_0001"
            )
        )

        second_permit = (
            "permit_duplicate_graph_0002"
        )

        with self.assertRaises(
            GraphAlreadyRegistered
        ):
            self.register(
                permit_id=second_permit
            )

        self.assertEqual(
            self.counts(),
            (1, 1),
        )
        self.assertIsNone(
            self.store.get_consumption(
                second_permit
            )
        )

    def test_two_registrations_form_reverified_chain(
        self,
    ):
        first = self.register(
            permit_id=(
                "permit_chain_graph_first_0001"
            )
        )
        second = self.register(
            selected_proposal=(
                self.second_proposal
            ),
            permit_id=(
                "permit_chain_graph_second_0002"
            ),
        )

        self.assertEqual(
            second["registration"][
                "previous_registration_digest"
            ],
            first["registration"][
                "registration_digest"
            ],
        )

        verification = (
            self.store.verify_registration_chain(
                **self.verification_inputs(
                    self.first_proposal,
                    self.second_proposal,
                )
            )
        )
        self.assertEqual(
            verification["status"],
            "VERIFIED",
        )
        self.assertEqual(
            verification["registrations"],
            2,
        )
        self.assertEqual(
            verification[
                "cryptographic_permits_reverified"
            ],
            2,
        )
        self.assertEqual(
            verification[
                "causal_claims_authorized"
            ],
            0,
        )

    def test_closure_tampering_is_detected(
        self,
    ):
        self.register()

        with self.store._connect() as connection:
            row = connection.execute(
                """
                SELECT permit_id, closure_json
                FROM causal_graph_permit_consumptions
                """
            ).fetchone()
            closure = json.loads(
                row["closure_json"]
            )
            closure[
                "causal_claim_authorized"
            ] = True
            connection.execute(
                """
                UPDATE causal_graph_permit_consumptions
                SET closure_json = ?
                WHERE permit_id = ?
                """,
                (
                    json.dumps(
                        closure,
                        sort_keys=True,
                        separators=(",", ":"),
                    ),
                    row["permit_id"],
                ),
            )

        with self.assertRaisesRegex(
            GraphRegistryVerificationError,
            r"closure.*digest mismatch",
        ):
            self.store.verify_registration_chain(
                **self.verification_inputs()
            )

    def test_consumption_resolves_unknown_caller_outcome(
        self,
    ):
        permit_id = (
            "permit_unknown_outcome_0001"
        )
        result = self.register(
            permit_id=permit_id
        )

        recovered = (
            self.store.get_consumption(
                permit_id
            )
        )

        self.assertIsNotNone(recovered)
        self.assertEqual(
            recovered["closure"][
                "closure_digest"
            ],
            result["closure"][
                "closure_digest"
            ],
        )
        self.assertTrue(
            recovered["closure"][
                "single_use_consumed"
            ]
        )

    def test_graph_tampering_is_detected(
        self,
    ):
        self.register()

        with self.store._connect() as connection:
            row = connection.execute(
                """
                SELECT graph_digest, graph_json
                FROM registered_causal_graphs
                """
            ).fetchone()
            graph = json.loads(
                row["graph_json"]
            )
            graph["assumption_notes"].append(
                "tampered note"
            )
            connection.execute(
                """
                UPDATE registered_causal_graphs
                SET graph_json = ?
                WHERE graph_digest = ?
                """,
                (
                    json.dumps(
                        graph,
                        sort_keys=True,
                        separators=(",", ":"),
                    ),
                    row["graph_digest"],
                ),
            )

        with self.assertRaisesRegex(
            GraphRegistryVerificationError,
            "graph digest mismatch",
        ):
            self.store.verify_registration_chain(
                **self.verification_inputs()
            )


if __name__ == "__main__":
    unittest.main()
