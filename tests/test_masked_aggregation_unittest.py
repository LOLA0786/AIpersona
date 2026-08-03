import base64
import copy
import json
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from src.math_stack.masked_aggregation import (
    FIELD_MODULUS,
    SESSION_SPEC,
    MaskedAggregationCoordinator,
    MaskedAggregationError,
    create_dropout_reveal,
    create_masked_contribution,
    mask_commitment,
    pair_id,
)


QUERY_DIGEST = "sha256:" + "a" * 64


def b64url(value):
    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


class ProtocolFixture:
    def __init__(self):
        self.clients = [
            "client:" + character * 32
            for character in (
                "a",
                "b",
                "c",
                "d",
                "e",
            )
        ]
        self.private_keys = {
            client: Ed25519PrivateKey.generate()
            for client in self.clients
        }
        self.masks = {}
        counter = 1

        for left_index, left in enumerate(
            self.clients
        ):
            for right in self.clients[
                left_index + 1:
            ]:
                self.masks[
                    pair_id(left, right)
                ] = 100_000 + counter * 997
                counter += 1

        participants = []
        for index, client in enumerate(
            self.clients,
            start=1,
        ):
            public_bytes = (
                self.private_keys[
                    client
                ].public_key().public_bytes(
                    encoding=(
                        serialization.Encoding.Raw
                    ),
                    format=(
                        serialization.PublicFormat.Raw
                    ),
                )
            )
            participants.append(
                {
                    "client_scope_id": client,
                    "signing_key_id": (
                        f"key_masked_client_{index:02d}"
                    ),
                    "signing_public_key_b64url": (
                        b64url(public_bytes)
                    ),
                }
            )

        commitments = {}
        for left_index, left in enumerate(
            self.clients
        ):
            for right in self.clients[
                left_index + 1:
            ]:
                key = pair_id(left, right)
                commitments[key] = mask_commitment(
                    session_id=(
                        "agg_purchase_mean_0001"
                    ),
                    query_digest=QUERY_DIGEST,
                    first_client=left,
                    second_client=right,
                    mask=self.masks[key],
                )

        self.session = {
            "session_spec": SESSION_SPEC,
            "session_id": (
                "agg_purchase_mean_0001"
            ),
            "query_digest": QUERY_DIGEST,
            "participants": participants,
            "pairwise_mask_commitments": (
                commitments
            ),
            "minimum_survivors": 4,
            "fixed_point_scale": 1_000_000,
            "lower": 0.0,
            "upper": 1.0,
            "field_modulus": FIELD_MODULUS,
        }
        self.values = {
            client: 0.1 * (index + 1)
            for index, client in enumerate(
                self.clients
            )
        }

    def masks_for(self, client):
        return {
            peer: self.masks[
                pair_id(client, peer)
            ]
            for peer in self.clients
            if peer != client
        }

    def contribution(self, client):
        return create_masked_contribution(
            self.session,
            client_scope_id=client,
            value=self.values[client],
            pairwise_masks=self.masks_for(
                client
            ),
            signing_private_key=(
                self.private_keys[client]
            ),
        )

    def reveal(self, survivor, dropped):
        return create_dropout_reveal(
            self.session,
            survivor_client_id=survivor,
            dropped_client_id=dropped,
            pairwise_mask=self.masks[
                pair_id(survivor, dropped)
            ],
            signing_private_key=(
                self.private_keys[survivor]
            ),
        )


class MaskedAggregationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ProtocolFixture()
        self.coordinator = (
            MaskedAggregationCoordinator()
        )

    def test_complete_round_recovers_only_aggregate(self):
        contributions = [
            self.fixture.contribution(client)
            for client in self.fixture.clients
        ]
        result = self.coordinator.aggregate(
            self.fixture.session,
            contributions,
        )

        self.assertAlmostEqual(
            result["aggregate_mean"],
            0.3,
            places=6,
        )
        self.assertEqual(
            result["pairwise_mask_cancellation"],
            "VERIFIED",
        )
        self.assertEqual(
            result["production_security_status"],
            "NOT_CLAIMED",
        )
        self.assertNotIn(
            "client:",
            json.dumps(result),
        )

        for contribution in contributions:
            self.assertNotIn(
                "value",
                contribution["payload"],
            )

    def test_one_dropout_is_reconstructed(self):
        dropped = self.fixture.clients[-1]
        survivors = self.fixture.clients[:-1]

        contributions = [
            self.fixture.contribution(client)
            for client in survivors
        ]
        reveals = [
            self.fixture.reveal(
                survivor,
                dropped,
            )
            for survivor in survivors
        ]

        result = self.coordinator.aggregate(
            self.fixture.session,
            contributions,
            dropout_reveals=reveals,
        )

        self.assertEqual(
            result["survivor_count"],
            4,
        )
        self.assertEqual(
            result["dropout_count"],
            1,
        )
        self.assertAlmostEqual(
            result["aggregate_mean"],
            0.25,
            places=6,
        )

    def test_missing_dropout_reveal_fails_closed(self):
        dropped = self.fixture.clients[-1]
        survivors = self.fixture.clients[:-1]
        contributions = [
            self.fixture.contribution(client)
            for client in survivors
        ]
        reveals = [
            self.fixture.reveal(
                survivor,
                dropped,
            )
            for survivor in survivors[:-1]
        ]

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "missing 1 required",
        ):
            self.coordinator.aggregate(
                self.fixture.session,
                contributions,
                dropout_reveals=reveals,
            )

    def test_tampered_contribution_signature_is_rejected(self):
        contributions = [
            self.fixture.contribution(client)
            for client in self.fixture.clients
        ]
        tampered = copy.deepcopy(
            contributions[0]
        )
        original = int(
            tampered["payload"][
                "masked_value"
            ]
        )
        tampered["payload"][
            "masked_value"
        ] = str(original + 1)
        contributions[0] = tampered

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "signed protocol message is invalid",
        ):
            self.coordinator.aggregate(
                self.fixture.session,
                contributions,
            )

    def test_below_survivor_threshold_fails(self):
        contributions = [
            self.fixture.contribution(client)
            for client in self.fixture.clients[:3]
        ]

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "below threshold",
        ):
            self.coordinator.aggregate(
                self.fixture.session,
                contributions,
            )

    def test_incorrect_pairwise_mask_is_rejected_client_side(self):
        client = self.fixture.clients[0]
        masks = self.fixture.masks_for(
            client
        )
        peer = sorted(masks)[0]
        masks[peer] += 1

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "does not match session commitment",
        ):
            create_masked_contribution(
                self.fixture.session,
                client_scope_id=client,
                value=0.2,
                pairwise_masks=masks,
                signing_private_key=(
                    self.fixture.private_keys[
                        client
                    ]
                ),
            )

    def test_duplicate_contribution_is_rejected(self):
        contributions = [
            self.fixture.contribution(client)
            for client in self.fixture.clients
        ]
        contributions.append(
            copy.deepcopy(contributions[0])
        )

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "duplicate client contribution",
        ):
            self.coordinator.aggregate(
                self.fixture.session,
                contributions,
            )

    def test_missing_pair_commitment_invalidates_session(self):
        session = copy.deepcopy(
            self.fixture.session
        )
        first_key = next(
            iter(
                session[
                    "pairwise_mask_commitments"
                ]
            )
        )
        del session[
            "pairwise_mask_commitments"
        ][first_key]

        with self.assertRaisesRegex(
            MaskedAggregationError,
            "exactly one commitment",
        ):
            self.coordinator.aggregate(
                session,
                [],
            )


if __name__ == "__main__":
    unittest.main()
