"""Client-level differential privacy with atomic budget accounting.

This implements central differential privacy. It does not claim cryptographic
secure aggregation: the trusted aggregation boundary temporarily receives
pseudonymous client contributions but never persists them.
"""

from __future__ import annotations

import json
import math
import re
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from typing import Any

from src.math_stack.observed_evidence import (
    canonical_digest,
)


DP_RELEASE_SPEC = "aipersona-client-dp-release/1.0"

_DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")
_CLIENT_PATTERN = re.compile(r"^client:[a-f0-9]{16,64}$")
_RELEASE_PATTERN = re.compile(r"^dprel_[a-zA-Z0-9_-]{8,80}$")


class PrivacyReleaseError(RuntimeError):
    """Base error for governed DP releases."""


class PrivacyBudgetExhausted(PrivacyReleaseError):
    """Raised when the requested release exceeds its budget."""


class DPReleaseAlreadyExists(PrivacyReleaseError):
    """Raised when a release ID or exact query was already consumed."""


class DPReleaseVerificationError(PrivacyReleaseError):
    """Raised when the DP release chain has been altered."""


def _json_text(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    )


def _operation_time(
    value: datetime | None,
) -> datetime:
    current = value or datetime.now(timezone.utc)

    if current.tzinfo is None:
        raise PrivacyReleaseError(
            "operation time must include a timezone"
        )

    return current.astimezone(timezone.utc)


def _validate_digest(name: str, value: str) -> None:
    if not _DIGEST_PATTERN.fullmatch(value):
        raise PrivacyReleaseError(
            f"{name} must be a lowercase sha256:<64 hex> digest"
        )


def _laplace_noise(
    scale: float,
) -> float:
    if scale <= 0:
        return 0.0

    # SystemRandom uses the operating system's secure randomness.
    uniform = secrets.SystemRandom().random() - 0.5
    return (
        -scale
        * math.copysign(1.0, uniform)
        * math.log(1.0 - 2.0 * abs(uniform))
    )


class SQLitePrivacyBudgetStore:
    """Atomically consume privacy budget and record DP releases."""

    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        self._initialize_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path,
            timeout=5.0,
            isolation_level=None,
        )
        connection.row_factory = sqlite3.Row
        connection.execute(
            "PRAGMA journal_mode = WAL"
        )
        connection.execute(
            "PRAGMA synchronous = FULL"
        )
        connection.execute(
            "PRAGMA busy_timeout = 5000"
        )
        return connection

    def _initialize_schema(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS privacy_budgets (
                    scope_digest TEXT PRIMARY KEY,
                    maximum_epsilon REAL NOT NULL,
                    consumed_epsilon REAL NOT NULL,
                    version INTEGER NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS dp_releases (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    release_id TEXT NOT NULL UNIQUE,
                    query_digest TEXT NOT NULL UNIQUE,
                    scope_digest TEXT NOT NULL,
                    epsilon REAL NOT NULL,
                    release_json TEXT NOT NULL,
                    release_digest TEXT NOT NULL UNIQUE,
                    previous_release_digest TEXT,
                    released_at TEXT NOT NULL,
                    FOREIGN KEY(scope_digest)
                        REFERENCES privacy_budgets(scope_digest)
                );

                CREATE INDEX IF NOT EXISTS
                    idx_dp_release_scope
                ON dp_releases(
                    scope_digest,
                    sequence
                );
                """
            )

    def initialize_budget(
        self,
        scope_digest: str,
        *,
        maximum_epsilon: float,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        _validate_digest(
            "scope_digest",
            scope_digest,
        )

        if (
            not math.isfinite(maximum_epsilon)
            or maximum_epsilon <= 0
        ):
            raise PrivacyReleaseError(
                "maximum_epsilon must be finite and positive"
            )

        operation_time = _operation_time(now)
        connection = self._connect()

        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                """
                SELECT
                    maximum_epsilon,
                    consumed_epsilon,
                    version
                FROM privacy_budgets
                WHERE scope_digest = ?
                """,
                (scope_digest,),
            ).fetchone()

            if existing is not None:
                if not math.isclose(
                    float(existing["maximum_epsilon"]),
                    float(maximum_epsilon),
                    rel_tol=0,
                    abs_tol=1e-12,
                ):
                    raise PrivacyReleaseError(
                        "privacy budget already exists "
                        "with a different maximum"
                    )

                connection.execute("COMMIT")
                return {
                    "status": "ALREADY_INITIALIZED",
                    "scope_digest": scope_digest,
                    "maximum_epsilon": float(
                        existing["maximum_epsilon"]
                    ),
                    "consumed_epsilon": float(
                        existing["consumed_epsilon"]
                    ),
                    "version": int(
                        existing["version"]
                    ),
                }

            connection.execute(
                """
                INSERT INTO privacy_budgets(
                    scope_digest,
                    maximum_epsilon,
                    consumed_epsilon,
                    version,
                    updated_at
                )
                VALUES (?, ?, 0.0, 0, ?)
                """,
                (
                    scope_digest,
                    float(maximum_epsilon),
                    operation_time.isoformat(),
                ),
            )
            connection.execute("COMMIT")

            return {
                "status": "INITIALIZED",
                "scope_digest": scope_digest,
                "maximum_epsilon": float(
                    maximum_epsilon
                ),
                "consumed_epsilon": 0.0,
                "version": 0,
            }

        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()

    def release_client_mean(
        self,
        *,
        scope_digest: str,
        release_id: str,
        query_label: str,
        client_values: dict[str, float],
        epsilon: float,
        lower: float = 0.0,
        upper: float = 1.0,
        minimum_clients: int = 5,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Release a client-level DP mean under replacement adjacency."""

        _validate_digest(
            "scope_digest",
            scope_digest,
        )

        if not _RELEASE_PATTERN.fullmatch(
            release_id
        ):
            raise PrivacyReleaseError(
                "invalid release_id"
            )

        if not query_label.strip() or len(query_label) > 120:
            raise PrivacyReleaseError(
                "query_label must contain 1-120 characters"
            )

        if (
            not math.isfinite(epsilon)
            or epsilon <= 0
        ):
            raise PrivacyReleaseError(
                "epsilon must be finite and positive"
            )

        if (
            not math.isfinite(lower)
            or not math.isfinite(upper)
            or lower >= upper
        ):
            raise PrivacyReleaseError(
                "invalid contribution bounds"
            )

        if minimum_clients < 3:
            raise PrivacyReleaseError(
                "minimum_clients must be at least three"
            )

        if len(client_values) < minimum_clients:
            raise PrivacyReleaseError(
                f"release requires at least "
                f"{minimum_clients} clients"
            )

        bounded: list[float] = []
        contribution_digests: list[str] = []

        for client_scope_id in sorted(client_values):
            if not _CLIENT_PATTERN.fullmatch(
                client_scope_id
            ):
                raise PrivacyReleaseError(
                    "all client IDs must be pseudonymous"
                )

            value = float(
                client_values[client_scope_id]
            )
            if not math.isfinite(value):
                raise PrivacyReleaseError(
                    "client contribution must be finite"
                )

            clipped = max(
                lower,
                min(upper, value),
            )
            bounded.append(clipped)
            contribution_digests.append(
                canonical_digest(
                    {
                        "client_scope_id": (
                            client_scope_id
                        ),
                        "bounded_value": clipped,
                    }
                )
            )

        client_count = len(bounded)
        query_contract = {
            "scope_digest": scope_digest,
            "query_label": query_label,
            "adjacency": (
                "replace_one_client_fixed_cohort"
            ),
            "client_count": client_count,
            "lower": lower,
            "upper": upper,
            "contribution_digests": sorted(
                contribution_digests
            ),
        }
        query_digest = canonical_digest(
            query_contract
        )

        sensitivity = (
            upper - lower
        ) / client_count
        noise_scale = sensitivity / epsilon
        operation_time = _operation_time(now)

        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")

            existing = connection.execute(
                """
                SELECT release_id
                FROM dp_releases
                WHERE release_id = ?
                   OR query_digest = ?
                """,
                (
                    release_id,
                    query_digest,
                ),
            ).fetchone()

            if existing is not None:
                raise DPReleaseAlreadyExists(
                    "release ID or exact query "
                    "was already consumed"
                )

            budget = connection.execute(
                """
                SELECT
                    maximum_epsilon,
                    consumed_epsilon,
                    version
                FROM privacy_budgets
                WHERE scope_digest = ?
                """,
                (scope_digest,),
            ).fetchone()

            if budget is None:
                raise PrivacyReleaseError(
                    "privacy budget is not initialized"
                )

            consumed_before = float(
                budget["consumed_epsilon"]
            )
            consumed_after = (
                consumed_before + epsilon
            )
            maximum = float(
                budget["maximum_epsilon"]
            )

            if consumed_after > maximum + 1e-12:
                raise PrivacyBudgetExhausted(
                    "privacy budget exhausted"
                )

            # Raw mean remains in memory only.
            raw_mean = mean(bounded)
            noisy_mean = raw_mean + _laplace_noise(
                noise_scale
            )

            # Clipping a DP result is valid post-processing.
            noisy_mean = max(
                lower,
                min(upper, noisy_mean),
            )

            previous = connection.execute(
                """
                SELECT release_digest
                FROM dp_releases
                ORDER BY sequence DESC
                LIMIT 1
                """
            ).fetchone()
            previous_digest = (
                previous["release_digest"]
                if previous is not None
                else None
            )

            release = {
                "release_spec": DP_RELEASE_SPEC,
                "release_id": release_id,
                "scope_digest": scope_digest,
                "query_digest": query_digest,
                "query_label": query_label,
                "mechanism": "LAPLACE",
                "privacy_unit": "PSEUDONYMOUS_CLIENT",
                "adjacency": (
                    "replace_one_client_fixed_cohort"
                ),
                "epsilon": epsilon,
                "delta": 0.0,
                "client_count": client_count,
                "minimum_clients": minimum_clients,
                "bounds": {
                    "lower": lower,
                    "upper": upper,
                },
                "sensitivity": sensitivity,
                "noise_scale": noise_scale,
                "noisy_mean": noisy_mean,
                "budget_before": consumed_before,
                "budget_after": consumed_after,
                "budget_maximum": maximum,
                "budget_version_before": int(
                    budget["version"]
                ),
                "budget_version_after": int(
                    budget["version"]
                ) + 1,
                "randomness_source": (
                    "OS_SECURE_SYSTEM_RANDOM"
                ),
                "aggregation_boundary": (
                    "CENTRAL_DP_WITH_CLIENT_CLIPPING"
                ),
                "cryptographic_secure_aggregation": (
                    "NOT_IMPLEMENTED"
                ),
                "raw_mean_retained": False,
                "raw_client_values_retained": False,
                "client_identifiers_retained": False,
                "previous_release_digest": (
                    previous_digest
                ),
                "released_at": (
                    operation_time.isoformat()
                ),
                "retryable": False,
            }
            release["release_digest"] = (
                canonical_digest(release)
            )

            updated = connection.execute(
                """
                UPDATE privacy_budgets
                SET
                    consumed_epsilon = ?,
                    version = version + 1,
                    updated_at = ?
                WHERE
                    scope_digest = ?
                    AND version = ?
                    AND consumed_epsilon = ?
                """,
                (
                    consumed_after,
                    operation_time.isoformat(),
                    scope_digest,
                    int(budget["version"]),
                    consumed_before,
                ),
            )

            if updated.rowcount != 1:
                raise PrivacyReleaseError(
                    "privacy budget changed during release"
                )

            connection.execute(
                """
                INSERT INTO dp_releases(
                    release_id,
                    query_digest,
                    scope_digest,
                    epsilon,
                    release_json,
                    release_digest,
                    previous_release_digest,
                    released_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    release_id,
                    query_digest,
                    scope_digest,
                    epsilon,
                    _json_text(release),
                    release["release_digest"],
                    previous_digest,
                    operation_time.isoformat(),
                ),
            )

            connection.execute("COMMIT")
            return release

        except sqlite3.IntegrityError as error:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise PrivacyReleaseError(
                "atomic DP release failed"
            ) from error
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()

    def get_budget(
        self,
        scope_digest: str,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    maximum_epsilon,
                    consumed_epsilon,
                    version
                FROM privacy_budgets
                WHERE scope_digest = ?
                """,
                (scope_digest,),
            ).fetchone()

        if row is None:
            return None

        maximum = float(row["maximum_epsilon"])
        consumed = float(
            row["consumed_epsilon"]
        )
        return {
            "scope_digest": scope_digest,
            "maximum_epsilon": maximum,
            "consumed_epsilon": consumed,
            "remaining_epsilon": (
                maximum - consumed
            ),
            "version": int(row["version"]),
        }

    def get_release(
        self,
        release_id: str,
    ) -> dict[str, Any] | None:
        """Resolve an uncertain release without spending budget again."""

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT release_json
                FROM dp_releases
                WHERE release_id = ?
                """,
                (release_id,),
            ).fetchone()

        if row is None:
            return None

        return json.loads(row["release_json"])

    def verify_release_chain(
        self,
    ) -> dict[str, Any]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    sequence,
                    release_json,
                    release_digest,
                    previous_release_digest
                FROM dp_releases
                ORDER BY sequence ASC
                """
            ).fetchall()

        previous = None

        for row in rows:
            try:
                release = json.loads(
                    row["release_json"]
                )
            except json.JSONDecodeError as error:
                raise DPReleaseVerificationError(
                    f"invalid release JSON at "
                    f"sequence {row['sequence']}"
                ) from error

            supplied = release.pop(
                "release_digest",
                None,
            )
            expected = canonical_digest(
                release
            )

            if supplied != expected:
                raise DPReleaseVerificationError(
                    f"release digest mismatch at "
                    f"sequence {row['sequence']}"
                )

            if supplied != row["release_digest"]:
                raise DPReleaseVerificationError(
                    f"stored release digest mismatch at "
                    f"sequence {row['sequence']}"
                )

            if (
                release["previous_release_digest"]
                != previous
                or row["previous_release_digest"]
                != previous
            ):
                raise DPReleaseVerificationError(
                    f"release chain mismatch at "
                    f"sequence {row['sequence']}"
                )

            previous = supplied

        return {
            "status": "VERIFIED",
            "releases": len(rows),
            "head_release_digest": previous,
        }
