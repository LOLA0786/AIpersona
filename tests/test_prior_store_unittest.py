import base64
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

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
    canonical_bytes,
    canonical_digest,
)
from src.math_stack.prior_learning import (
    MultiClientPriorLearner,
    PriorScope,
    PriorState,
)
from src.math_stack.prior_store import (
    PriorClosureVerificationError,
    PriorPermitAlreadyConsumed,
    SQLitePriorStore,
    StalePriorStateError,
)


NOW = datetime(
    2026,
    8,
    3,
    13,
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


def initial_prior():
    return PriorState(
        prior_id="prior_india_food_purchase",
        version=0,
        scope=PriorScope(
            prior_key=(
                "india:food:completed_purchase"
            ),
            market="India",
            category="food",
            outcome_name="completed_purchase",
            scenario_digests=(SCENARIO,),
        ),
        alpha=1.0,
        beta=9.0,
    )


def evidence_for(offset):
    records = []

    for index, client_character in enumerate(
        ("a", "b", "c"),
        start=1,
    ):
        records.append(
            OutcomeEvidence.from_dict(
                {
                    "evidence_id": (
                        f"ev_store_{offset:02d}_"
                        f"{index:04d}"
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
                    "successes": (
                        30 + offset + index * 5
                    ),
                    "trials": 500,
                    "design": "randomized_pilot",
                    "collected_at": (
                        "2026-08-03T12:00:00Z"
                    ),
                    "source_digest": SOURCE,
                    "randomization_digest": (
                        PROTOCOL
                    ),
                }
            )
        )

    return records


def proposal_for(prior, offset=0):
    return MultiClientPriorLearner().propose(
        prior,
        evidence_for(offset),
    )


def authority():
    private_key = Ed25519PrivateKey.generate()
    public_bytes = (
        private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=(
                serialization.PublicFormat.Raw
            ),
        )
    )
    trust_bundle = {
        "trust_spec": TRUST_SPEC,
        "keys": [
            {
                "key_id": (
                    "key_prior_authority_store"
                ),
                "algorithm": "Ed25519",
                "public_key_b64url": b64url(
                    public_bytes
                ),
                "status": "ACTIVE",
            }
        ],
    }
    return private_key, trust_bundle


def permit_for(
    proposal,
    private_key,
    trust_bundle,
    *,
    permit_id="permit_store_update_0001",
):
    payload = {
        "permit_spec": PERMIT_SPEC,
        "permit_id": permit_id,
        "decision": "ALLOW",
        "issued_at": NOW.isoformat(),
        "expires_at": (
            NOW + timedelta(minutes=5)
        ).isoformat(),
        "signer_key_id": (
            "key_prior_authority_store"
        ),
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
    return {
        "payload": payload,
        "signature": b64url(
            private_key.sign(
                canonical_bytes(payload)
            )
        ),
    }


def rehydrate_from_document(document):
    scope_document = document["scope"]
    return PriorState(
        prior_id=document["prior_id"],
        version=document["version"],
        scope=PriorScope(
            prior_key=scope_document[
                "prior_key"
            ],
            market=scope_document["market"],
            category=scope_document["category"],
            outcome_name=scope_document[
                "outcome_name"
            ],
            scenario_digests=tuple(
                scope_document[
                    "scenario_digests"
                ]
            ),
        ),
        alpha=document["alpha"],
        beta=document["beta"],
        previous_state_digest=document[
            "previous_state_digest"
        ],
    )


class PriorStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database_path = (
            Path(self.temp.name)
            / "governed_priors.sqlite3"
        )
        self.store = SQLitePriorStore(
            self.database_path
        )
        self.prior = initial_prior()
        self.store.initialize_prior(
            self.prior,
            now=NOW,
        )
        (
            self.private_key,
            self.trust_bundle,
        ) = authority()

    def tearDown(self):
        self.temp.cleanup()

    def test_initialization_is_idempotent(self):
        result = self.store.initialize_prior(
            self.prior,
            now=NOW,
        )

        self.assertEqual(
            result["status"],
            "ALREADY_INITIALIZED",
        )
        state = self.store.get_state(
            self.prior.prior_id
        )
        self.assertEqual(
            state["state_digest"],
            self.prior.state_digest,
        )

    def test_valid_permit_updates_state_atomically(self):
        proposal = proposal_for(self.prior)
        permit = permit_for(
            proposal,
            self.private_key,
            self.trust_bundle,
        )

        closure = self.store.apply_authorized_update(
            proposal,
            permit,
            self.trust_bundle,
            now=NOW,
        )

        self.assertEqual(
            closure["effect"],
            "PRIOR_STATE_UPDATED",
        )
        self.assertTrue(
            closure["mutation_applied"]
        )
        self.assertTrue(
            closure["single_use_consumed"]
        )

        state = self.store.get_state(
            self.prior.prior_id
        )
        self.assertEqual(state["version"], 1)
        self.assertEqual(
            state["state_digest"],
            proposal["proposed_state"][
                "state_digest"
            ],
        )

    def test_permit_is_single_use(self):
        proposal = proposal_for(self.prior)
        permit = permit_for(
            proposal,
            self.private_key,
            self.trust_bundle,
        )
        self.store.apply_authorized_update(
            proposal,
            permit,
            self.trust_bundle,
            now=NOW,
        )

        with self.assertRaises(
            PriorPermitAlreadyConsumed
        ):
            self.store.apply_authorized_update(
                proposal,
                permit,
                self.trust_bundle,
                now=NOW,
            )

    def test_stale_source_state_is_rejected(self):
        first_proposal = proposal_for(
            self.prior,
            offset=0,
        )
        first_permit = permit_for(
            first_proposal,
            self.private_key,
            self.trust_bundle,
            permit_id=(
                "permit_store_update_first"
            ),
        )
        self.store.apply_authorized_update(
            first_proposal,
            first_permit,
            self.trust_bundle,
            now=NOW,
        )

        stale_proposal = proposal_for(
            self.prior,
            offset=10,
        )
        stale_permit = permit_for(
            stale_proposal,
            self.private_key,
            self.trust_bundle,
            permit_id=(
                "permit_store_update_stale"
            ),
        )

        with self.assertRaises(
            StalePriorStateError
        ):
            self.store.apply_authorized_update(
                stale_proposal,
                stale_permit,
                self.trust_bundle,
                now=NOW,
            )

    def test_invalid_signature_leaves_state_unchanged(self):
        proposal = proposal_for(self.prior)
        permit = permit_for(
            proposal,
            self.private_key,
            self.trust_bundle,
        )
        permit["signature"] = (
            "A" + permit["signature"][1:]
        )

        with self.assertRaises(
            PriorAuthorizationError
        ):
            self.store.apply_authorized_update(
                proposal,
                permit,
                self.trust_bundle,
                now=NOW,
            )

        state = self.store.get_state(
            self.prior.prior_id
        )
        self.assertEqual(state["version"], 0)
        self.assertEqual(
            state["state_digest"],
            self.prior.state_digest,
        )

    def test_two_updates_form_verified_chain(self):
        first_proposal = proposal_for(
            self.prior,
            offset=0,
        )
        first_permit = permit_for(
            first_proposal,
            self.private_key,
            self.trust_bundle,
            permit_id=(
                "permit_store_chain_first"
            ),
        )
        self.store.apply_authorized_update(
            first_proposal,
            first_permit,
            self.trust_bundle,
            now=NOW,
        )

        state_document = self.store.get_state(
            self.prior.prior_id
        )
        second_prior = rehydrate_from_document(
            state_document
        )
        second_proposal = proposal_for(
            second_prior,
            offset=20,
        )
        second_permit = permit_for(
            second_proposal,
            self.private_key,
            self.trust_bundle,
            permit_id=(
                "permit_store_chain_second"
            ),
        )
        self.store.apply_authorized_update(
            second_proposal,
            second_permit,
            self.trust_bundle,
            now=NOW + timedelta(seconds=10),
        )

        verification = (
            self.store.verify_closure_chain()
        )
        self.assertEqual(
            verification["status"],
            "VERIFIED",
        )
        self.assertEqual(
            verification["closures"],
            2,
        )

        state = self.store.get_state(
            self.prior.prior_id
        )
        self.assertEqual(state["version"], 2)

    def test_consumption_resolves_unknown_caller_outcome(self):
        proposal = proposal_for(self.prior)
        permit = permit_for(
            proposal,
            self.private_key,
            self.trust_bundle,
        )
        closure = self.store.apply_authorized_update(
            proposal,
            permit,
            self.trust_bundle,
            now=NOW,
        )

        resolved = self.store.get_consumption(
            permit["payload"]["permit_id"]
        )
        self.assertEqual(
            resolved["closure_digest"],
            closure["closure_digest"],
        )
        self.assertFalse(resolved["retryable"])

    def test_closure_tampering_is_detected(self):
        proposal = proposal_for(self.prior)
        permit = permit_for(
            proposal,
            self.private_key,
            self.trust_bundle,
        )
        self.store.apply_authorized_update(
            proposal,
            permit,
            self.trust_bundle,
            now=NOW,
        )

        connection = sqlite3.connect(
            self.database_path
        )
        try:
            row = connection.execute(
                """
                SELECT sequence, closure_json
                FROM permit_consumptions
                LIMIT 1
                """
            ).fetchone()
            document = json.loads(row[1])
            document["effect"] = (
                "TAMPERED_EFFECT"
            )
            connection.execute(
                """
                UPDATE permit_consumptions
                SET closure_json = ?
                WHERE sequence = ?
                """,
                (
                    json.dumps(document),
                    row[0],
                ),
            )
            connection.commit()
        finally:
            connection.close()

        with self.assertRaises(
            PriorClosureVerificationError
        ):
            self.store.verify_closure_chain()


if __name__ == "__main__":
    unittest.main()
