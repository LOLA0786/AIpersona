"""Atomic single-use registry for governed causal graph proposals."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .causal_graph_authorization import (
    CausalGraphPermitVerifier,
)
from .constrained_causal_discovery import (
    DiscoveryProposal,
)
from .prior_authorization import (
    canonical_digest,
)


REGISTRATION_SPEC = (
    "aipersona-causal-graph-registration/1.0"
)
REGISTRATION_CLOSURE_SPEC = (
    "aipersona-causal-graph-registration-closure/1.0"
)


class CausalGraphRegistryError(
    RuntimeError
):
    """Base registry failure."""


class GraphPermitAlreadyConsumed(
    CausalGraphRegistryError
):
    """Raised when a single-use graph permit is reused."""


class GraphAlreadyRegistered(
    CausalGraphRegistryError
):
    """Raised when the exact graph is already registered."""


class GraphRegistryVerificationError(
    CausalGraphRegistryError
):
    """Raised when registry evidence fails verification."""


def _json_text(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def _operation_time(
    now: datetime | None,
) -> datetime:
    result = (
        now
        if now is not None
        else datetime.now(timezone.utc)
    )

    if result.tzinfo is None:
        raise CausalGraphRegistryError(
            "operation time must include timezone"
        )

    return result.astimezone(timezone.utc)


def _parse_json(
    text: str,
    *,
    description: str,
) -> dict[str, Any]:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        raise GraphRegistryVerificationError(
            f"invalid {description} JSON"
        ) from error

    if not isinstance(value, dict):
        raise GraphRegistryVerificationError(
            f"{description} must be an object"
        )

    return value


def _verify_embedded_digest(
    artifact: dict[str, Any],
    *,
    digest_field: str,
    description: str,
) -> str:
    mutable = dict(artifact)
    supplied = mutable.pop(
        digest_field,
        None,
    )
    expected = canonical_digest(
        mutable
    )

    if supplied != expected:
        raise GraphRegistryVerificationError(
            f"{description} digest mismatch"
        )

    return supplied


class SQLiteCausalGraphRegistry:
    def __init__(
        self,
        database_path: str | Path,
    ):
        self.database_path = Path(
            database_path
        )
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
                CREATE TABLE IF NOT EXISTS
                registered_causal_graphs(
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    graph_id TEXT NOT NULL,
                    graph_version INTEGER NOT NULL,
                    graph_digest TEXT NOT NULL UNIQUE,
                    proposal_digest TEXT NOT NULL UNIQUE,
                    graph_json TEXT NOT NULL,
                    registration_json TEXT NOT NULL,
                    registration_digest TEXT NOT NULL UNIQUE,
                    previous_registration_digest TEXT,
                    registered_at TEXT NOT NULL,
                    UNIQUE(graph_id, graph_version)
                );

                CREATE TABLE IF NOT EXISTS
                causal_graph_permit_consumptions(
                    permit_id TEXT PRIMARY KEY,
                    permit_digest TEXT NOT NULL UNIQUE,
                    proposal_digest TEXT NOT NULL,
                    graph_digest TEXT NOT NULL,
                    registration_digest TEXT NOT NULL UNIQUE,
                    permit_envelope_json TEXT NOT NULL,
                    verification_receipt_json TEXT NOT NULL,
                    closure_json TEXT NOT NULL,
                    closure_digest TEXT NOT NULL UNIQUE,
                    consumed_at TEXT NOT NULL
                );
                """
            )

    def register_authorized_graph(
        self,
        *,
        envelope: dict[str, Any],
        proposal: DiscoveryProposal,
        trust_bundle: dict[str, Any],
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Verify and atomically register one sensitivity-only graph."""

        operation_time = _operation_time(now)

        verification_receipt = (
            CausalGraphPermitVerifier().verify(
                envelope=envelope,
                proposal=proposal,
                trust_bundle=trust_bundle,
                now=operation_time,
            )
        )

        permit_id = verification_receipt[
            "permit_id"
        ]
        permit_digest = (
            verification_receipt[
                "permit_digest"
            ]
        )
        graph = proposal.candidate_graph
        graph_payload = graph.to_payload()
        graph_digest = graph.graph_digest
        proposal_digest = (
            proposal.proposal_digest
        )

        connection = self._connect()

        try:
            connection.execute(
                "BEGIN IMMEDIATE"
            )

            consumed = connection.execute(
                """
                SELECT permit_id
                FROM causal_graph_permit_consumptions
                WHERE permit_id = ?
                   OR permit_digest = ?
                """,
                (
                    permit_id,
                    permit_digest,
                ),
            ).fetchone()

            if consumed is not None:
                raise GraphPermitAlreadyConsumed(
                    "causal graph permit was already consumed"
                )

            existing_graph = connection.execute(
                """
                SELECT graph_digest
                FROM registered_causal_graphs
                WHERE graph_digest = ?
                   OR proposal_digest = ?
                   OR (
                       graph_id = ?
                       AND graph_version = ?
                   )
                """,
                (
                    graph_digest,
                    proposal_digest,
                    graph.graph_id,
                    graph.version,
                ),
            ).fetchone()

            if existing_graph is not None:
                raise GraphAlreadyRegistered(
                    "causal graph or proposal "
                    "is already registered"
                )

            previous = connection.execute(
                """
                SELECT registration_digest
                FROM registered_causal_graphs
                ORDER BY sequence DESC
                LIMIT 1
                """
            ).fetchone()

            previous_digest = (
                previous["registration_digest"]
                if previous is not None
                else None
            )

            registration = {
                "registration_spec": (
                    REGISTRATION_SPEC
                ),
                "graph_id": graph.graph_id,
                "graph_version": (
                    graph.version
                ),
                "graph_digest": graph_digest,
                "proposal_digest": (
                    proposal_digest
                ),
                "dataset_digest": (
                    proposal.dataset_digest
                ),
                "constraints_digest": (
                    proposal.constraints_digest
                ),
                "permit_id": permit_id,
                "permit_digest": (
                    permit_digest
                ),
                "verification_receipt_digest": (
                    verification_receipt[
                        "receipt_digest"
                    ]
                ),
                "registration_status": (
                    "REGISTERED_FOR_SENSITIVITY_REVIEW"
                ),
                "registration_scope": (
                    "SENSITIVITY_REVIEW_ONLY"
                ),
                "causal_claim_authorized": False,
                "commercial_forecast_authorized": False,
                "production_use_authorized": False,
                "model_execution_authority": "NONE",
                "previous_registration_digest": (
                    previous_digest
                ),
                "registered_at": (
                    operation_time.isoformat()
                ),
            }
            registration[
                "registration_digest"
            ] = canonical_digest(
                registration
            )

            closure = {
                "closure_spec": (
                    REGISTRATION_CLOSURE_SPEC
                ),
                "outcome": "REGISTERED",
                "permit_id": permit_id,
                "permit_digest": permit_digest,
                "proposal_digest": (
                    proposal_digest
                ),
                "graph_digest": graph_digest,
                "registration_digest": (
                    registration[
                        "registration_digest"
                    ]
                ),
                "previous_registration_digest": (
                    previous_digest
                ),
                "single_use_consumed": True,
                "mutation_applied": True,
                "mutation_scope": (
                    "SENSITIVITY_REVIEW_REGISTRY_ONLY"
                ),
                "causal_claim_authorized": False,
                "commercial_forecast_authorized": False,
                "production_use_authorized": False,
                "closed_at": (
                    operation_time.isoformat()
                ),
                "retryable": False,
            }
            closure["closure_digest"] = (
                canonical_digest(closure)
            )

            connection.execute(
                """
                INSERT INTO registered_causal_graphs(
                    graph_id,
                    graph_version,
                    graph_digest,
                    proposal_digest,
                    graph_json,
                    registration_json,
                    registration_digest,
                    previous_registration_digest,
                    registered_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    graph.graph_id,
                    graph.version,
                    graph_digest,
                    proposal_digest,
                    _json_text(graph_payload),
                    _json_text(registration),
                    registration[
                        "registration_digest"
                    ],
                    previous_digest,
                    operation_time.isoformat(),
                ),
            )

            connection.execute(
                """
                INSERT INTO causal_graph_permit_consumptions(
                    permit_id,
                    permit_digest,
                    proposal_digest,
                    graph_digest,
                    registration_digest,
                    permit_envelope_json,
                    verification_receipt_json,
                    closure_json,
                    closure_digest,
                    consumed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    permit_id,
                    permit_digest,
                    proposal_digest,
                    graph_digest,
                    registration[
                        "registration_digest"
                    ],
                    _json_text(envelope),
                    _json_text(
                        verification_receipt
                    ),
                    _json_text(closure),
                    closure[
                        "closure_digest"
                    ],
                    operation_time.isoformat(),
                ),
            )

            connection.execute("COMMIT")

            return {
                "verification_receipt": (
                    verification_receipt
                ),
                "registration": registration,
                "closure": closure,
            }

        except sqlite3.IntegrityError as error:
            if connection.in_transaction:
                connection.execute(
                    "ROLLBACK"
                )
            raise CausalGraphRegistryError(
                "atomic graph registration failed"
            ) from error
        except Exception:
            if connection.in_transaction:
                connection.execute(
                    "ROLLBACK"
                )
            raise
        finally:
            connection.close()

    def get_registration(
        self,
        *,
        graph_id: str,
        graph_version: int,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    graph_json,
                    registration_json
                FROM registered_causal_graphs
                WHERE graph_id = ?
                  AND graph_version = ?
                """,
                (
                    graph_id,
                    graph_version,
                ),
            ).fetchone()

        if row is None:
            return None

        return {
            "graph": _parse_json(
                row["graph_json"],
                description="graph",
            ),
            "registration": _parse_json(
                row["registration_json"],
                description="registration",
            ),
        }

    def get_consumption(
        self,
        permit_id: str,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    verification_receipt_json,
                    closure_json
                FROM causal_graph_permit_consumptions
                WHERE permit_id = ?
                """,
                (permit_id,),
            ).fetchone()

        if row is None:
            return None

        return {
            "verification_receipt": (
                _parse_json(
                    row[
                        "verification_receipt_json"
                    ],
                    description=(
                        "verification receipt"
                    ),
                )
            ),
            "closure": _parse_json(
                row["closure_json"],
                description="closure",
            ),
        }

    def verify_registration_chain(
        self,
        *,
        proposals_by_digest: dict[
            str,
            DiscoveryProposal,
        ],
        trust_bundles_by_digest: dict[
            str,
            dict[str, Any],
        ],
    ) -> dict[str, Any]:
        """Reverify graph, signature, registration, and closure evidence."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    graphs.sequence,
                    graphs.graph_id,
                    graphs.graph_version,
                    graphs.graph_digest,
                    graphs.proposal_digest,
                    graphs.graph_json,
                    graphs.registration_json,
                    graphs.registration_digest,
                    graphs.previous_registration_digest,
                    permits.permit_envelope_json,
                    permits.verification_receipt_json,
                    permits.closure_json,
                    permits.closure_digest
                FROM registered_causal_graphs AS graphs
                LEFT JOIN causal_graph_permit_consumptions AS permits
                  ON permits.registration_digest =
                     graphs.registration_digest
                ORDER BY graphs.sequence ASC
                """
            ).fetchall()

        previous_digest = None
        reverified_permits = 0

        for row in rows:
            sequence = int(row["sequence"])

            if (
                row["permit_envelope_json"]
                is None
            ):
                raise GraphRegistryVerificationError(
                    f"missing permit closure at "
                    f"sequence {sequence}"
                )

            graph_payload = _parse_json(
                row["graph_json"],
                description=(
                    f"graph at sequence {sequence}"
                ),
            )
            actual_graph_digest = (
                canonical_digest(
                    graph_payload
                )
            )

            if (
                actual_graph_digest
                != row["graph_digest"]
            ):
                raise GraphRegistryVerificationError(
                    f"graph digest mismatch at "
                    f"sequence {sequence}"
                )

            registration = _parse_json(
                row["registration_json"],
                description=(
                    f"registration at sequence "
                    f"{sequence}"
                ),
            )
            registration_digest = (
                _verify_embedded_digest(
                    registration,
                    digest_field=(
                        "registration_digest"
                    ),
                    description=(
                        f"registration at sequence "
                        f"{sequence}"
                    ),
                )
            )

            if (
                registration_digest
                != row["registration_digest"]
            ):
                raise GraphRegistryVerificationError(
                    f"stored registration digest "
                    f"mismatch at sequence {sequence}"
                )

            if (
                registration[
                    "previous_registration_digest"
                ]
                != previous_digest
                or row[
                    "previous_registration_digest"
                ]
                != previous_digest
            ):
                raise GraphRegistryVerificationError(
                    f"registration chain mismatch "
                    f"at sequence {sequence}"
                )

            if (
                registration["graph_digest"]
                != row["graph_digest"]
                or registration[
                    "proposal_digest"
                ]
                != row["proposal_digest"]
                or registration[
                    "graph_id"
                ]
                != row["graph_id"]
                or registration[
                    "graph_version"
                ]
                != row["graph_version"]
            ):
                raise GraphRegistryVerificationError(
                    f"registration binding mismatch "
                    f"at sequence {sequence}"
                )

            if (
                registration[
                    "causal_claim_authorized"
                ]
                is not False
                or registration[
                    "commercial_forecast_authorized"
                ]
                is not False
                or registration[
                    "production_use_authorized"
                ]
                is not False
            ):
                raise GraphRegistryVerificationError(
                    f"forbidden authority claim at "
                    f"sequence {sequence}"
                )

            proposal = proposals_by_digest.get(
                row["proposal_digest"]
            )
            if proposal is None:
                raise GraphRegistryVerificationError(
                    f"proposal artifact unavailable "
                    f"at sequence {sequence}"
                )

            if (
                proposal.candidate_graph.graph_digest
                != row["graph_digest"]
                or proposal.candidate_graph.to_payload()
                != graph_payload
            ):
                raise GraphRegistryVerificationError(
                    f"proposal graph mismatch at "
                    f"sequence {sequence}"
                )

            receipt = _parse_json(
                row["verification_receipt_json"],
                description=(
                    f"verification receipt at "
                    f"sequence {sequence}"
                ),
            )
            _verify_embedded_digest(
                receipt,
                digest_field="receipt_digest",
                description=(
                    f"verification receipt at "
                    f"sequence {sequence}"
                ),
            )

            trust_digest = receipt[
                "trust_bundle_digest"
            ]
            trust_bundle = (
                trust_bundles_by_digest.get(
                    trust_digest
                )
            )
            if trust_bundle is None:
                raise GraphRegistryVerificationError(
                    f"trust artifact unavailable "
                    f"at sequence {sequence}"
                )

            envelope = _parse_json(
                row["permit_envelope_json"],
                description=(
                    f"permit envelope at sequence "
                    f"{sequence}"
                ),
            )

            try:
                verification_time = (
                    datetime.fromisoformat(
                        receipt["verified_at"]
                    )
                )
            except (
                KeyError,
                TypeError,
                ValueError,
            ) as error:
                raise GraphRegistryVerificationError(
                    f"invalid verification time at "
                    f"sequence {sequence}"
                ) from error

            reverified = (
                CausalGraphPermitVerifier().verify(
                    envelope=envelope,
                    proposal=proposal,
                    trust_bundle=trust_bundle,
                    now=verification_time,
                )
            )

            if reverified != receipt:
                raise GraphRegistryVerificationError(
                    f"permit reverification mismatch "
                    f"at sequence {sequence}"
                )

            reverified_permits += 1

            closure = _parse_json(
                row["closure_json"],
                description=(
                    f"closure at sequence {sequence}"
                ),
            )
            closure_digest = (
                _verify_embedded_digest(
                    closure,
                    digest_field=(
                        "closure_digest"
                    ),
                    description=(
                        f"closure at sequence "
                        f"{sequence}"
                    ),
                )
            )

            if (
                closure_digest
                != row["closure_digest"]
            ):
                raise GraphRegistryVerificationError(
                    f"stored closure digest mismatch "
                    f"at sequence {sequence}"
                )

            if (
                closure["registration_digest"]
                != registration_digest
                or closure["graph_digest"]
                != row["graph_digest"]
                or closure["proposal_digest"]
                != row["proposal_digest"]
                or closure[
                    "previous_registration_digest"
                ]
                != previous_digest
                or closure[
                    "single_use_consumed"
                ]
                is not True
                or closure["mutation_applied"]
                is not True
                or closure[
                    "causal_claim_authorized"
                ]
                is not False
                or closure[
                    "commercial_forecast_authorized"
                ]
                is not False
                or closure[
                    "production_use_authorized"
                ]
                is not False
            ):
                raise GraphRegistryVerificationError(
                    f"closure binding mismatch at "
                    f"sequence {sequence}"
                )

            previous_digest = (
                registration_digest
            )

        return {
            "status": "VERIFIED",
            "registrations": len(rows),
            "cryptographic_permits_reverified": (
                reverified_permits
            ),
            "head_registration_digest": (
                previous_digest
            ),
            "causal_claims_authorized": 0,
            "commercial_forecasts_authorized": 0,
        }
