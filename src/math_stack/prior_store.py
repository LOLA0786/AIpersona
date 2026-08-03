"""Atomic, single-use storage for authorized AIpersona prior updates."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.math_stack.prior_authorization import (
    PriorPermitVerifier,
    canonical_digest,
)
from src.math_stack.prior_learning import (
    PriorScope,
    PriorState,
)


CLOSURE_SPEC = "aipersona-prior-update-closure/1.0"


class PriorStoreError(RuntimeError):
    """Base error for governed prior-state storage."""


class PriorPermitAlreadyConsumed(PriorStoreError):
    """Raised when a single-use permit is presented again."""


class StalePriorStateError(PriorStoreError):
    """Raised when the authorized source state is no longer current."""


class PriorClosureVerificationError(PriorStoreError):
    """Raised when the closure chain is invalid."""


def _json_text(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    )


def _utc_now(
    value: datetime | None = None,
) -> datetime:
    current = value or datetime.now(timezone.utc)

    if current.tzinfo is None:
        raise PriorStoreError(
            "operation time must include a timezone"
        )

    return current.astimezone(timezone.utc)


def _rehydrate_state(
    document: dict[str, Any],
) -> PriorState:
    required = {
        "prior_id",
        "version",
        "scope",
        "scope_digest",
        "alpha",
        "beta",
        "previous_state_digest",
        "state_digest",
    }

    if set(document) != required:
        raise PriorStoreError(
            "proposed state has invalid fields"
        )

    scope_document = document["scope"]
    scope_required = {
        "prior_key",
        "market",
        "category",
        "outcome_name",
        "scenario_digests",
    }

    if not isinstance(scope_document, dict):
        raise PriorStoreError(
            "proposed state scope must be an object"
        )

    if set(scope_document) != scope_required:
        raise PriorStoreError(
            "proposed state scope has invalid fields"
        )

    scope = PriorScope(
        prior_key=str(
            scope_document["prior_key"]
        ),
        market=str(scope_document["market"]),
        category=str(scope_document["category"]),
        outcome_name=str(
            scope_document["outcome_name"]
        ),
        scenario_digests=tuple(
            str(item)
            for item in scope_document[
                "scenario_digests"
            ]
        ),
    )

    if document["scope_digest"] != scope.scope_digest:
        raise PriorStoreError(
            "proposed state scope digest mismatch"
        )

    state = PriorState(
        prior_id=str(document["prior_id"]),
        version=int(document["version"]),
        scope=scope,
        alpha=float(document["alpha"]),
        beta=float(document["beta"]),
        previous_state_digest=document[
            "previous_state_digest"
        ],
    )

    if document["state_digest"] != state.state_digest:
        raise PriorStoreError(
            "proposed state digest mismatch"
        )

    expected_document = {
        **state.canonical_payload(),
        "state_digest": state.state_digest,
    }
    if document != expected_document:
        raise PriorStoreError(
            "proposed state is not canonical"
        )

    return state


class SQLitePriorStore:
    """Transactional shared-prior store.

    SQLite BEGIN IMMEDIATE provides a serialization point. Permit consumption,
    state replacement and closure creation commit in one transaction.
    """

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
            "PRAGMA foreign_keys = ON"
        )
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
                CREATE TABLE IF NOT EXISTS prior_states (
                    prior_id TEXT PRIMARY KEY,
                    version INTEGER NOT NULL,
                    state_digest TEXT NOT NULL UNIQUE,
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS permit_consumptions (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    permit_id TEXT NOT NULL UNIQUE,
                    proposal_digest TEXT NOT NULL UNIQUE,
                    prior_id TEXT NOT NULL,
                    from_state_digest TEXT NOT NULL,
                    to_state_digest TEXT NOT NULL,
                    closure_json TEXT NOT NULL,
                    closure_digest TEXT NOT NULL UNIQUE,
                    previous_closure_digest TEXT,
                    consumed_at TEXT NOT NULL,
                    FOREIGN KEY(prior_id)
                        REFERENCES prior_states(prior_id)
                );

                CREATE INDEX IF NOT EXISTS
                    idx_prior_consumptions_prior
                ON permit_consumptions(
                    prior_id,
                    sequence
                );
                """
            )

    def initialize_prior(
        self,
        prior: PriorState,
        *,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        operation_time = _utc_now(now)
        document = {
            **prior.canonical_payload(),
            "state_digest": prior.state_digest,
        }

        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                """
                SELECT state_digest, state_json
                FROM prior_states
                WHERE prior_id = ?
                """,
                (prior.prior_id,),
            ).fetchone()

            if existing is not None:
                if (
                    existing["state_digest"]
                    != prior.state_digest
                ):
                    raise PriorStoreError(
                        "prior already exists with a different state"
                    )

                connection.execute("COMMIT")
                return {
                    "status": "ALREADY_INITIALIZED",
                    "prior_id": prior.prior_id,
                    "state_digest": prior.state_digest,
                }

            connection.execute(
                """
                INSERT INTO prior_states(
                    prior_id,
                    version,
                    state_digest,
                    state_json,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    prior.prior_id,
                    prior.version,
                    prior.state_digest,
                    _json_text(document),
                    operation_time.isoformat(),
                ),
            )
            connection.execute("COMMIT")
            return {
                "status": "INITIALIZED",
                "prior_id": prior.prior_id,
                "state_digest": prior.state_digest,
            }
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()

    def apply_authorized_update(
        self,
        proposal: dict[str, Any],
        permit_envelope: dict[str, Any],
        trust_bundle: dict[str, Any],
        *,
        verifier: PriorPermitVerifier | None = None,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Verify, consume and apply one prior update atomically."""

        operation_time = _utc_now(now)
        permit_verifier = (
            verifier or PriorPermitVerifier()
        )

        verification = permit_verifier.verify(
            permit_envelope,
            proposal,
            trust_bundle,
            now=operation_time,
        )
        permit_id = verification["permit_id"]
        proposed_document = proposal.get(
            "proposed_state"
        )

        if not isinstance(proposed_document, dict):
            raise PriorStoreError(
                "proposal has no proposed state"
            )

        proposed_state = _rehydrate_state(
            proposed_document
        )

        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")

            consumed = connection.execute(
                """
                SELECT closure_json
                FROM permit_consumptions
                WHERE permit_id = ?
                """,
                (permit_id,),
            ).fetchone()

            if consumed is not None:
                raise PriorPermitAlreadyConsumed(
                    f"permit already consumed: {permit_id}"
                )

            current = connection.execute(
                """
                SELECT
                    version,
                    state_digest,
                    state_json
                FROM prior_states
                WHERE prior_id = ?
                """,
                (proposal["prior_id"],),
            ).fetchone()

            if current is None:
                raise PriorStoreError(
                    f"prior is not initialized: "
                    f"{proposal['prior_id']}"
                )

            if (
                current["version"]
                != proposal["from_version"]
                or current["state_digest"]
                != proposal["from_state_digest"]
            ):
                raise StalePriorStateError(
                    "current prior does not match the "
                    "authorized source state"
                )

            if (
                proposed_state.prior_id
                != proposal["prior_id"]
            ):
                raise PriorStoreError(
                    "proposed state prior_id mismatch"
                )

            if (
                proposed_state.version
                != int(current["version"]) + 1
            ):
                raise PriorStoreError(
                    "proposed state must increment version by one"
                )

            if (
                proposed_state.previous_state_digest
                != current["state_digest"]
            ):
                raise PriorStoreError(
                    "proposed state does not bind current state"
                )

            previous = connection.execute(
                """
                SELECT closure_digest
                FROM permit_consumptions
                ORDER BY sequence DESC
                LIMIT 1
                """
            ).fetchone()
            previous_closure_digest = (
                previous["closure_digest"]
                if previous is not None
                else None
            )

            closure = {
                "closure_spec": CLOSURE_SPEC,
                "effect": "PRIOR_STATE_UPDATED",
                "conformance": (
                    "VERIFIED_CONFORMANT"
                ),
                "permit_id": permit_id,
                "prior_id": proposal["prior_id"],
                "from_version": proposal[
                    "from_version"
                ],
                "to_version": proposed_state.version,
                "from_state_digest": proposal[
                    "from_state_digest"
                ],
                "to_state_digest": (
                    proposed_state.state_digest
                ),
                "proposal_digest": proposal[
                    "proposal_digest"
                ],
                "authorization_verification_digest": (
                    verification[
                        "verification_receipt_digest"
                    ]
                ),
                "permit_payload_digest": verification[
                    "permit_payload_digest"
                ],
                "signature_digest": verification[
                    "signature_digest"
                ],
                "trust_bundle_digest": verification[
                    "trust_bundle_digest"
                ],
                "previous_closure_digest": (
                    previous_closure_digest
                ),
                "consumed_at": (
                    operation_time.isoformat()
                ),
                "mutation_applied": True,
                "single_use_consumed": True,
                "retryable": False,
            }
            closure["closure_digest"] = (
                canonical_digest(closure)
            )

            updated = connection.execute(
                """
                UPDATE prior_states
                SET
                    version = ?,
                    state_digest = ?,
                    state_json = ?,
                    updated_at = ?
                WHERE
                    prior_id = ?
                    AND version = ?
                    AND state_digest = ?
                """,
                (
                    proposed_state.version,
                    proposed_state.state_digest,
                    _json_text(proposed_document),
                    operation_time.isoformat(),
                    proposal["prior_id"],
                    proposal["from_version"],
                    proposal["from_state_digest"],
                ),
            )

            if updated.rowcount != 1:
                raise StalePriorStateError(
                    "prior changed during authorized update"
                )

            connection.execute(
                """
                INSERT INTO permit_consumptions(
                    permit_id,
                    proposal_digest,
                    prior_id,
                    from_state_digest,
                    to_state_digest,
                    closure_json,
                    closure_digest,
                    previous_closure_digest,
                    consumed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    permit_id,
                    proposal["proposal_digest"],
                    proposal["prior_id"],
                    proposal["from_state_digest"],
                    proposed_state.state_digest,
                    _json_text(closure),
                    closure["closure_digest"],
                    previous_closure_digest,
                    operation_time.isoformat(),
                ),
            )

            connection.execute("COMMIT")
            return closure

        except sqlite3.IntegrityError as error:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise PriorStoreError(
                "atomic permit consumption failed"
            ) from error
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()

    def get_state(
        self,
        prior_id: str,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT state_json
                FROM prior_states
                WHERE prior_id = ?
                """,
                (prior_id,),
            ).fetchone()

        if row is None:
            return None
        return json.loads(row["state_json"])

    def get_consumption(
        self,
        permit_id: str,
    ) -> dict[str, Any] | None:
        """Resolve uncertain caller outcomes without retrying mutation."""

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT closure_json
                FROM permit_consumptions
                WHERE permit_id = ?
                """,
                (permit_id,),
            ).fetchone()

        if row is None:
            return None
        return json.loads(row["closure_json"])

    def verify_closure_chain(
        self,
    ) -> dict[str, Any]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    sequence,
                    closure_json,
                    closure_digest,
                    previous_closure_digest
                FROM permit_consumptions
                ORDER BY sequence ASC
                """
            ).fetchall()

            states = connection.execute(
                """
                SELECT prior_id, state_digest
                FROM prior_states
                """
            ).fetchall()

        previous_digest = None
        last_state_by_prior: dict[str, str] = {}

        for row in rows:
            try:
                closure = json.loads(
                    row["closure_json"]
                )
            except json.JSONDecodeError as error:
                raise PriorClosureVerificationError(
                    f"invalid closure JSON at sequence "
                    f"{row['sequence']}"
                ) from error

            supplied_digest = closure.pop(
                "closure_digest",
                None,
            )
            expected_digest = canonical_digest(
                closure
            )

            if supplied_digest != expected_digest:
                raise PriorClosureVerificationError(
                    f"closure digest mismatch at "
                    f"sequence {row['sequence']}"
                )

            if (
                supplied_digest
                != row["closure_digest"]
            ):
                raise PriorClosureVerificationError(
                    f"stored closure digest mismatch at "
                    f"sequence {row['sequence']}"
                )

            if (
                closure["previous_closure_digest"]
                != previous_digest
                or row["previous_closure_digest"]
                != previous_digest
            ):
                raise PriorClosureVerificationError(
                    f"closure chain mismatch at "
                    f"sequence {row['sequence']}"
                )

            previous_digest = supplied_digest
            last_state_by_prior[
                closure["prior_id"]
            ] = closure["to_state_digest"]

        for state in states:
            expected = last_state_by_prior.get(
                state["prior_id"]
            )
            if (
                expected is not None
                and expected != state["state_digest"]
            ):
                raise PriorClosureVerificationError(
                    f"materialized state mismatch for "
                    f"{state['prior_id']}"
                )

        return {
            "status": "VERIFIED",
            "closures": len(rows),
            "head_closure_digest": previous_digest,
            "materialized_states": len(states),
        }
