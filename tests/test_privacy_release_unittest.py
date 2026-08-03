import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from src.math_stack.privacy_release import (
    DPReleaseAlreadyExists,
    DPReleaseVerificationError,
    PrivacyBudgetExhausted,
    PrivacyReleaseError,
    SQLitePrivacyBudgetStore,
)


NOW = datetime(
    2026,
    8,
    3,
    14,
    0,
    tzinfo=timezone.utc,
)
SCOPE = "sha256:" + "a" * 64


def clients(offset=0.0):
    return {
        "client:" + character * 32: (
            0.05 + index * 0.02 + offset
        )
        for index, character in enumerate(
            ("a", "b", "c", "d", "e"),
            start=1,
        )
    }


class PrivacyReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database_path = (
            Path(self.temp.name)
            / "privacy.sqlite3"
        )
        self.store = SQLitePrivacyBudgetStore(
            self.database_path
        )
        self.store.initialize_budget(
            SCOPE,
            maximum_epsilon=2.0,
            now=NOW,
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_release_consumes_budget_without_raw_retention(self):
        release = self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_purchase_mean_0001",
            query_label="cross-client purchase mean",
            client_values=clients(),
            epsilon=0.5,
            now=NOW,
        )

        self.assertEqual(
            release["mechanism"],
            "LAPLACE",
        )
        self.assertFalse(
            release["raw_mean_retained"]
        )
        self.assertFalse(
            release["raw_client_values_retained"]
        )
        self.assertFalse(
            release["client_identifiers_retained"]
        )
        self.assertEqual(
            release[
                "cryptographic_secure_aggregation"
            ],
            "NOT_IMPLEMENTED",
        )

        budget = self.store.get_budget(SCOPE)
        self.assertEqual(
            budget["consumed_epsilon"],
            0.5,
        )
        self.assertEqual(budget["version"], 1)

    def test_minimum_client_rule_fails_closed(self):
        too_small = dict(
            list(clients().items())[:4]
        )

        with self.assertRaisesRegex(
            PrivacyReleaseError,
            "at least 5 clients",
        ):
            self.store.release_client_mean(
                scope_digest=SCOPE,
                release_id=(
                    "dprel_too_small_0001"
                ),
                query_label="too small",
                client_values=too_small,
                epsilon=0.5,
                now=NOW,
            )

        self.assertEqual(
            self.store.get_budget(SCOPE)[
                "consumed_epsilon"
            ],
            0.0,
        )

    def test_budget_exhaustion_does_not_create_release(self):
        with self.assertRaises(
            PrivacyBudgetExhausted
        ):
            self.store.release_client_mean(
                scope_digest=SCOPE,
                release_id=(
                    "dprel_over_budget_0001"
                ),
                query_label="over budget",
                client_values=clients(),
                epsilon=2.5,
                now=NOW,
            )

        self.assertIsNone(
            self.store.get_release(
                "dprel_over_budget_0001"
            )
        )
        self.assertEqual(
            self.store.get_budget(SCOPE)[
                "consumed_epsilon"
            ],
            0.0,
        )

    def test_release_id_is_single_use(self):
        self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_single_use_0001",
            query_label="single use",
            client_values=clients(),
            epsilon=0.5,
            now=NOW,
        )

        with self.assertRaises(
            DPReleaseAlreadyExists
        ):
            self.store.release_client_mean(
                scope_digest=SCOPE,
                release_id=(
                    "dprel_single_use_0001"
                ),
                query_label="changed query",
                client_values=clients(
                    offset=0.01
                ),
                epsilon=0.5,
                now=NOW,
            )

        self.assertEqual(
            self.store.get_budget(SCOPE)[
                "consumed_epsilon"
            ],
            0.5,
        )

    def test_exact_query_cannot_be_released_twice(self):
        self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_query_first_0001",
            query_label="same query",
            client_values=clients(),
            epsilon=0.5,
            now=NOW,
        )

        with self.assertRaises(
            DPReleaseAlreadyExists
        ):
            self.store.release_client_mean(
                scope_digest=SCOPE,
                release_id=(
                    "dprel_query_second_0001"
                ),
                query_label="same query",
                client_values=clients(),
                epsilon=0.5,
                now=NOW,
            )

    def test_client_contributions_are_clipped(self):
        values = clients()
        first_client = sorted(values)[0]
        values[first_client] = 10_000.0

        release = self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_clipping_0001",
            query_label="bounded query",
            client_values=values,
            epsilon=1.0,
            lower=0.0,
            upper=1.0,
            now=NOW,
        )

        self.assertGreaterEqual(
            release["noisy_mean"],
            0.0,
        )
        self.assertLessEqual(
            release["noisy_mean"],
            1.0,
        )
        self.assertAlmostEqual(
            release["sensitivity"],
            0.2,
        )

    def test_two_releases_form_verified_chain(self):
        self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_chain_first_0001",
            query_label="first query",
            client_values=clients(),
            epsilon=0.5,
            now=NOW,
        )
        self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_chain_second_0001",
            query_label="second query",
            client_values=clients(
                offset=0.01
            ),
            epsilon=0.5,
            now=NOW,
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

    def test_release_tampering_is_detected(self):
        self.store.release_client_mean(
            scope_digest=SCOPE,
            release_id="dprel_tamper_0001",
            query_label="tamper test",
            client_values=clients(),
            epsilon=0.5,
            now=NOW,
        )

        connection = sqlite3.connect(
            self.database_path
        )
        try:
            row = connection.execute(
                """
                SELECT sequence, release_json
                FROM dp_releases
                LIMIT 1
                """
            ).fetchone()
            document = json.loads(row[1])
            document["epsilon"] = 99.0
            connection.execute(
                """
                UPDATE dp_releases
                SET release_json = ?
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
            DPReleaseVerificationError
        ):
            self.store.verify_release_chain()


if __name__ == "__main__":
    unittest.main()
