import copy
import inspect
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent),
)

from test_masked_aggregation_unittest import (
    ProtocolFixture,
)

from src.math_stack.masked_aggregation import (
    MaskedAggregationError,
    validate_session,
)
from src.math_stack.masked_dp_release import (
    MASKED_DP_RELEASE_SPEC,
    MaskedAggregatePrivacyStore,
    MaskedDPReleaseError,
)
from src.math_stack.privacy_release import (
    DPReleaseAlreadyExists,
    PrivacyBudgetExhausted,
    canonical_digest,
)


class MaskedDPReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = (
            tempfile.TemporaryDirectory()
        )
        self.addCleanup(
            self.temporary_directory.cleanup
        )

        database_path = (
            Path(self.temporary_directory.name)
            / "masked_dp.sqlite3"
        )
        self.store = MaskedAggregatePrivacyStore(
            database_path
        )
        self.scope_digest = canonical_digest(
            {
                "market": "india",
                "category": "commerce",
                "outcome": "purchase_intent",
            }
        )
        self.store.initialize_budget(
            scope_digest=self.scope_digest,
            maximum_epsilon=0.5,
        )

        self.fixture = ProtocolFixture()
        self.session_digest = validate_session(
            self.fixture.session
        )["session_digest"]

    def contributions(
        self,
        fixture=None,
        survivors=None,
    ):
        selected_fixture = (
            fixture or self.fixture
        )
        selected_survivors = (
            survivors
            if survivors is not None
            else selected_fixture.clients
        )
        return [
            selected_fixture.contribution(client)
            for client in selected_survivors
        ]

    def release(
        self,
        *,
        release_id="dprel_masked_0001",
        epsilon=0.1,
        fixture=None,
        contributions=None,
        dropout_reveals=None,
        minimum_clients=5,
    ):
        selected_fixture = (
            fixture or self.fixture
        )
        expected_digest = validate_session(
            selected_fixture.session
        )["session_digest"]

        return self.store.release_from_masked_contributions(
            scope_digest=self.scope_digest,
            release_id=release_id,
            query_label="purchase_intent_mean",
            session=selected_fixture.session,
            expected_session_digest=(
                expected_digest
            ),
            contributions=(
                contributions
                if contributions is not None
                else self.contributions(
                    selected_fixture
                )
            ),
            dropout_reveals=dropout_reveals,
            epsilon=epsilon,
            minimum_clients=minimum_clients,
        )

    def consumed_epsilon(self):
        with self.store._connect() as connection:
            row = connection.execute(
                """
                SELECT consumed_epsilon
                FROM privacy_budgets
                WHERE scope_digest = ?
                """,
                (self.scope_digest,),
            ).fetchone()
        return float(row["consumed_epsilon"])

    def release_count(self):
        with self.store._connect() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM dp_releases
                """
            ).fetchone()
        return int(row["count"])

    def test_verified_masked_release_retains_no_raw_data(
        self,
    ):
        release = self.release()

        self.assertEqual(
            release["release_spec"],
            MASKED_DP_RELEASE_SPEC,
        )
        self.assertEqual(
            release["client_count"],
            5,
        )
        self.assertFalse(
            release[
                "client_values_dictionary_accepted"
            ]
        )
        self.assertFalse(
            release[
                "raw_masked_aggregate_retained"
            ]
        )
        self.assertFalse(
            release["masked_contributions_retained"]
        )
        self.assertEqual(
            self.consumed_epsilon(),
            0.1,
        )

        serialized = json.dumps(
            release,
            sort_keys=True,
        )

        for client_id in self.fixture.clients:
            self.assertNotIn(
                client_id,
                serialized,
            )

        for forbidden_field in (
            '"aggregate_sum"',
            '"aggregate_mean"',
            '"masked_value"',
            '"signing_public_key_b64url"',
        ):
            self.assertNotIn(
                forbidden_field,
                serialized,
            )

        with self.store._connect() as connection:
            stored = connection.execute(
                """
                SELECT release_json
                FROM dp_releases
                """
            ).fetchone()["release_json"]

        for client_id in self.fixture.clients:
            self.assertNotIn(
                client_id,
                stored,
            )

        self.assertNotIn(
            '"aggregate_sum"',
            stored,
        )
        self.assertNotIn(
            '"aggregate_mean"',
            stored,
        )

    def test_public_api_never_accepts_raw_values_or_result(
        self,
    ):
        parameters = inspect.signature(
            self.store.release_from_masked_contributions
        ).parameters

        self.assertNotIn(
            "client_values",
            parameters,
        )
        self.assertNotIn(
            "masked_result",
            parameters,
        )
        self.assertIn(
            "contributions",
            parameters,
        )

    def test_tampered_contribution_does_not_consume_budget(
        self,
    ):
        contributions = copy.deepcopy(
            self.contributions()
        )
        envelope = contributions[0]

        signature_field = next(
            field_name
            for field_name, field_value
            in envelope.items()
            if (
                "signature" in field_name
                and isinstance(
                    field_value,
                    str,
                )
            )
        )
        original = envelope[signature_field]
        envelope[signature_field] = (
            ("A" if original[0] != "A" else "B")
            + original[1:]
        )

        with self.assertRaises(
            MaskedAggregationError
        ):
            self.release(
                contributions=contributions
            )

        self.assertEqual(
            self.consumed_epsilon(),
            0.0,
        )
        self.assertEqual(
            self.release_count(),
            0,
        )

    def test_session_digest_mismatch_fails_closed(
        self,
    ):
        wrong_digest = canonical_digest(
            {"different": "session"}
        )

        with self.assertRaises(
            MaskedDPReleaseError
        ):
            self.store.release_from_masked_contributions(
                scope_digest=self.scope_digest,
                release_id="dprel_wrong_session_0001",
                query_label="purchase_intent_mean",
                session=self.fixture.session,
                expected_session_digest=wrong_digest,
                contributions=self.contributions(),
                epsilon=0.1,
            )

        self.assertEqual(
            self.consumed_epsilon(),
            0.0,
        )

    def test_dp_minimum_survivors_fails_closed(
        self,
    ):
        dropped = self.fixture.clients[-1]
        survivors = self.fixture.clients[:-1]

        contributions = self.contributions(
            survivors=survivors
        )
        reveals = [
            self.fixture.reveal(
                survivor,
                dropped,
            )
            for survivor in survivors
        ]

        with self.assertRaisesRegex(
            MaskedDPReleaseError,
            "at least 5 surviving clients",
        ):
            self.release(
                contributions=contributions,
                dropout_reveals=reveals,
                minimum_clients=5,
            )

        self.assertEqual(
            self.consumed_epsilon(),
            0.0,
        )
        self.assertEqual(
            self.release_count(),
            0,
        )

    def test_same_masked_aggregate_is_single_use(
        self,
    ):
        contributions = self.contributions()

        self.release(
            release_id="dprel_masked_once_0001",
            contributions=contributions,
        )

        with self.assertRaises(
            DPReleaseAlreadyExists
        ):
            self.release(
                release_id="dprel_masked_twice_0002",
                contributions=contributions,
            )

        self.assertEqual(
            self.consumed_epsilon(),
            0.1,
        )
        self.assertEqual(
            self.release_count(),
            1,
        )

    def test_budget_exhaustion_is_atomic(
        self,
    ):
        with self.assertRaises(
            PrivacyBudgetExhausted
        ):
            self.release(
                release_id="dprel_budget_fail_0001",
                epsilon=0.6,
            )

        self.assertEqual(
            self.consumed_epsilon(),
            0.0,
        )
        self.assertEqual(
            self.release_count(),
            0,
        )

    def test_two_distinct_results_form_verified_chain(
        self,
    ):
        first = self.release(
            release_id="dprel_chain_first_0001",
            epsilon=0.1,
        )

        second_fixture = ProtocolFixture()
        second = self.release(
            release_id="dprel_chain_second_0002",
            epsilon=0.1,
            fixture=second_fixture,
        )

        self.assertEqual(
            second["previous_release_digest"],
            first["release_digest"],
        )

        verification = (
            self.store.verify_release_chain()
        )
        self.assertEqual(
            verification["status"],
            "VERIFIED",
        )
        self.assertEqual(
            verification["releases"],
            2,
        )
        self.assertEqual(
            verification[
                "head_release_digest"
            ],
            second["release_digest"],
        )
        self.assertEqual(
            self.consumed_epsilon(),
            0.2,
        )


if __name__ == "__main__":
    unittest.main()
