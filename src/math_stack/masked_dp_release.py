"""Atomic DP release directly from verified masked contributions.

Security boundary:

* Clients submit signed masked contributions, not raw client values.
* The coordinator verifies signatures, commitments, session binding,
  dropout reconstruction, and survivor threshold.
* Only the internally reconstructed aggregate reaches the DP mechanism.
* Privacy-budget consumption and release insertion are atomic.
* Neither masked contributions nor the unnoised aggregate are persisted.

This remains an executable reference protocol. It does not claim
production-grade secure aggregation.
"""

from __future__ import annotations

import json
import math
import re
import sqlite3
from datetime import datetime
from typing import Any

from .masked_aggregation import (
    RESULT_SPEC,
    MaskedAggregationCoordinator,
    validate_session,
)
from .privacy_release import (
    DPReleaseAlreadyExists,
    PrivacyBudgetExhausted,
    PrivacyReleaseError,
    SQLitePrivacyBudgetStore,
    _json_text,
    _laplace_noise,
    _operation_time,
    _validate_digest,
    canonical_digest,
)


MASKED_DP_RELEASE_SPEC = (
    "aipersona-masked-aggregate-dp-release/1.0"
)
MASKED_DP_QUERY_SPEC = (
    "aipersona-masked-aggregate-dp-query/1.0"
)

_RELEASE_PATTERN = re.compile(
    r"^dprel_[a-zA-Z0-9_-]{8,80}$"
)

KNOWN_MISSING_CONTROLS = (
    "authenticated pairwise key agreement",
    "threshold secret sharing of self masks",
    "zero-knowledge contribution range proofs",
    "malicious-client collusion analysis",
    "independent cryptographic review",
    "deployment across separate client trust domains",
)

_RESULT_FIELDS = {
    "result_spec",
    "session_id",
    "session_digest",
    "query_digest",
    "survivor_count",
    "dropout_count",
    "survivor_set_digest",
    "dropout_set_digest",
    "contribution_set_digest",
    "dropout_reveal_set_digest",
    "aggregate_sum",
    "aggregate_mean",
    "fixed_point_scale",
    "pairwise_mask_cancellation",
    "dropout_commitments",
    "contribution_signatures",
    "individual_values_released",
    "client_identifiers_in_result",
    "protocol_status",
    "production_security_status",
    "known_missing_controls",
    "result_digest",
}


class MaskedDPReleaseError(PrivacyReleaseError):
    """Raised when the masked-to-DP boundary fails closed."""


def _strict_integer(
    field_name: str,
    value: Any,
) -> int:
    if (
        not isinstance(value, int)
        or isinstance(value, bool)
    ):
        raise MaskedDPReleaseError(
            f"{field_name} must be an integer"
        )
    return value


def _finite_float(
    field_name: str,
    value: Any,
) -> float:
    if isinstance(value, bool):
        raise MaskedDPReleaseError(
            f"{field_name} must be numeric"
        )

    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise MaskedDPReleaseError(
            f"{field_name} must be numeric"
        ) from error

    if not math.isfinite(result):
        raise MaskedDPReleaseError(
            f"{field_name} must be finite"
        )

    return result


def _validate_internal_result(
    *,
    result: dict[str, Any],
    session: dict[str, Any],
    validated_session: dict[str, Any],
) -> dict[str, Any]:
    """Validate the coordinator result before DP budget consumption."""

    if not isinstance(result, dict):
        raise MaskedDPReleaseError(
            "masked aggregate result must be an object"
        )

    if set(result) != _RESULT_FIELDS:
        raise MaskedDPReleaseError(
            "masked aggregate result has invalid fields"
        )

    if result["result_spec"] != RESULT_SPEC:
        raise MaskedDPReleaseError(
            "unsupported masked aggregate result specification"
        )

    if result["session_id"] != session["session_id"]:
        raise MaskedDPReleaseError(
            "masked result session_id mismatch"
        )

    if (
        result["session_digest"]
        != validated_session["session_digest"]
    ):
        raise MaskedDPReleaseError(
            "masked result session digest mismatch"
        )

    if result["query_digest"] != session["query_digest"]:
        raise MaskedDPReleaseError(
            "masked result query digest mismatch"
        )

    for field_name in (
        "session_digest",
        "query_digest",
        "survivor_set_digest",
        "dropout_set_digest",
        "contribution_set_digest",
        "dropout_reveal_set_digest",
        "result_digest",
    ):
        _validate_digest(
            field_name,
            str(result[field_name]),
        )

    supplied_result_digest = result["result_digest"]
    result_body = dict(result)
    result_body.pop("result_digest")

    if (
        canonical_digest(result_body)
        != supplied_result_digest
    ):
        raise MaskedDPReleaseError(
            "masked aggregate result digest mismatch"
        )

    survivor_count = _strict_integer(
        "survivor_count",
        result["survivor_count"],
    )
    dropout_count = _strict_integer(
        "dropout_count",
        result["dropout_count"],
    )

    if survivor_count < 3 or dropout_count < 0:
        raise MaskedDPReleaseError(
            "invalid survivor or dropout count"
        )

    if (
        survivor_count + dropout_count
        != len(validated_session["client_ids"])
    ):
        raise MaskedDPReleaseError(
            "masked result participant count mismatch"
        )

    if (
        survivor_count
        < validated_session["minimum_survivors"]
    ):
        raise MaskedDPReleaseError(
            "masked result is below session threshold"
        )

    scale = _strict_integer(
        "fixed_point_scale",
        result["fixed_point_scale"],
    )
    if scale != validated_session["scale"]:
        raise MaskedDPReleaseError(
            "masked result fixed-point scale mismatch"
        )

    if (
        result["pairwise_mask_cancellation"]
        != "VERIFIED"
        or result["dropout_commitments"]
        != "VERIFIED"
        or result["contribution_signatures"]
        != "VERIFIED"
    ):
        raise MaskedDPReleaseError(
            "masked aggregation verification is incomplete"
        )

    if result["individual_values_released"] is not False:
        raise MaskedDPReleaseError(
            "individual values must not be released"
        )

    if result["client_identifiers_in_result"] is not False:
        raise MaskedDPReleaseError(
            "client identifiers must not enter the result"
        )

    if (
        result["protocol_status"]
        != "EXECUTABLE_REFERENCE_PROTOCOL"
    ):
        raise MaskedDPReleaseError(
            "unexpected masked aggregation protocol status"
        )

    if (
        result["production_security_status"]
        != "NOT_CLAIMED"
    ):
        raise MaskedDPReleaseError(
            "unsupported production-security claim"
        )

    if (
        not isinstance(
            result["known_missing_controls"],
            list,
        )
        or tuple(
            result["known_missing_controls"]
        )
        != KNOWN_MISSING_CONTROLS
    ):
        raise MaskedDPReleaseError(
            "masked aggregation limitation statement changed"
        )

    aggregate_sum = _finite_float(
        "aggregate_sum",
        result["aggregate_sum"],
    )
    aggregate_mean = _finite_float(
        "aggregate_mean",
        result["aggregate_mean"],
    )

    lower = float(validated_session["lower"])
    upper = float(validated_session["upper"])
    quantization_tolerance = (
        1.0 / scale + 1e-12
    )

    if not (
        lower - quantization_tolerance
        <= aggregate_mean
        <= upper + quantization_tolerance
    ):
        raise MaskedDPReleaseError(
            "masked aggregate mean is outside session bounds"
        )

    minimum_sum = survivor_count * lower
    maximum_sum = survivor_count * upper

    if not (
        minimum_sum - quantization_tolerance
        <= aggregate_sum
        <= maximum_sum + quantization_tolerance
    ):
        raise MaskedDPReleaseError(
            "masked aggregate sum is outside session bounds"
        )

    expected_mean = aggregate_sum / survivor_count
    if (
        abs(expected_mean - aggregate_mean)
        > quantization_tolerance
    ):
        raise MaskedDPReleaseError(
            "masked aggregate sum and mean are inconsistent"
        )

    return {
        "result_digest": supplied_result_digest,
        "session_digest": validated_session[
            "session_digest"
        ],
        "source_query_digest": session[
            "query_digest"
        ],
        "survivor_count": survivor_count,
        "dropout_count": dropout_count,
        "aggregate_mean": aggregate_mean,
        "lower": lower,
        "upper": upper,
    }


class MaskedAggregatePrivacyStore(
    SQLitePrivacyBudgetStore
):
    """DP ledger consuming signed masked contributions directly."""

    def release_from_masked_contributions(
        self,
        *,
        scope_digest: str,
        release_id: str,
        query_label: str,
        session: dict[str, Any],
        expected_session_digest: str,
        contributions: list[dict[str, Any]],
        dropout_reveals: list[
            dict[str, Any]
        ] | None = None,
        epsilon: float,
        minimum_clients: int = 5,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Verify, aggregate, privatize, and commit one release.

        expected_session_digest must come from deployment-owned
        configuration or an independently authorized policy artifact.
        It must not be selected by a model or untrusted client.
        """

        _validate_digest(
            "scope_digest",
            scope_digest,
        )
        _validate_digest(
            "expected_session_digest",
            expected_session_digest,
        )

        if not _RELEASE_PATTERN.fullmatch(
            str(release_id)
        ):
            raise MaskedDPReleaseError(
                "invalid release_id"
            )

        if (
            not isinstance(query_label, str)
            or not query_label.strip()
            or len(query_label.strip()) > 120
        ):
            raise MaskedDPReleaseError(
                "query_label must contain 1-120 characters"
            )
        normalized_query_label = (
            query_label.strip()
        )

        epsilon_value = _finite_float(
            "epsilon",
            epsilon,
        )
        if epsilon_value <= 0:
            raise MaskedDPReleaseError(
                "epsilon must be positive"
            )

        minimum_clients_value = _strict_integer(
            "minimum_clients",
            minimum_clients,
        )
        if minimum_clients_value < 3:
            raise MaskedDPReleaseError(
                "minimum_clients must be at least three"
            )

        if not isinstance(contributions, list):
            raise MaskedDPReleaseError(
                "contributions must be a list"
            )

        if (
            dropout_reveals is not None
            and not isinstance(dropout_reveals, list)
        ):
            raise MaskedDPReleaseError(
                "dropout_reveals must be a list"
            )

        validated_session = validate_session(
            session
        )

        if (
            validated_session["session_digest"]
            != expected_session_digest
        ):
            raise MaskedDPReleaseError(
                "session does not match the deployment-owned digest"
            )

        # The aggregate is produced inside this boundary. Callers cannot
        # submit a self-asserted aggregate result.
        coordinator = MaskedAggregationCoordinator()
        internal_result = coordinator.aggregate(
            session,
            contributions,
            dropout_reveals=dropout_reveals,
        )

        validated_result = (
            _validate_internal_result(
                result=internal_result,
                session=session,
                validated_session=validated_session,
            )
        )

        client_count = validated_result[
            "survivor_count"
        ]
        if client_count < minimum_clients_value:
            raise MaskedDPReleaseError(
                f"release requires at least "
                f"{minimum_clients_value} surviving clients"
            )

        lower = validated_result["lower"]
        upper = validated_result["upper"]

        sensitivity = (
            upper - lower
        ) / client_count
        noise_scale = (
            sensitivity / epsilon_value
        )

        # This digest deliberately excludes query_label and scope.
        # Relabelling or moving the same aggregate to another privacy
        # scope cannot evade the SQLite uniqueness constraint.
        dp_query_digest = canonical_digest(
            {
                "query_spec": MASKED_DP_QUERY_SPEC,
                "masked_result_digest": (
                    validated_result[
                        "result_digest"
                    ]
                ),
            }
        )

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
                    dp_query_digest,
                ),
            ).fetchone()

            if existing is not None:
                raise DPReleaseAlreadyExists(
                    "release ID or masked aggregate "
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
                raise MaskedDPReleaseError(
                    "privacy budget is not initialized"
                )

            consumed_before = float(
                budget["consumed_epsilon"]
            )
            consumed_after = (
                consumed_before + epsilon_value
            )
            maximum = float(
                budget["maximum_epsilon"]
            )

            if consumed_after > maximum + 1e-12:
                raise PrivacyBudgetExhausted(
                    "privacy budget exhausted"
                )

            # The unnoised aggregate exists in memory only.
            noisy_mean = (
                validated_result["aggregate_mean"]
                + _laplace_noise(noise_scale)
            )

            # Clipping is valid DP post-processing.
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
                "release_spec": (
                    MASKED_DP_RELEASE_SPEC
                ),
                "release_id": release_id,
                "scope_digest": scope_digest,
                "query_digest": dp_query_digest,
                "query_label": (
                    normalized_query_label
                ),
                "source_query_digest": (
                    validated_result[
                        "source_query_digest"
                    ]
                ),
                "session_digest": (
                    validated_result[
                        "session_digest"
                    ]
                ),
                "masked_result_digest": (
                    validated_result[
                        "result_digest"
                    ]
                ),
                "mechanism": "LAPLACE",
                "privacy_unit": (
                    "SURVIVING_PSEUDONYMOUS_CLIENT"
                ),
                "adjacency": (
                    "replace_one_client_fixed_survivor_cohort"
                ),
                "epsilon": epsilon_value,
                "delta": 0.0,
                "client_count": client_count,
                "dropout_count": (
                    validated_result[
                        "dropout_count"
                    ]
                ),
                "minimum_clients": (
                    minimum_clients_value
                ),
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
                    "SIGNED_MASKED_CONTRIBUTIONS_TO_CENTRAL_DP"
                ),
                "masked_protocol_status": (
                    "EXECUTABLE_REFERENCE_PROTOCOL"
                ),
                "cryptographic_secure_aggregation": (
                    "REFERENCE_PROTOCOL_NOT_PRODUCTION_SECURITY_CLAIM"
                ),
                "production_security_status": (
                    "NOT_CLAIMED"
                ),
                "known_missing_controls": list(
                    KNOWN_MISSING_CONTROLS
                ),
                "individual_values_received": False,
                "individual_values_released": False,
                "client_values_dictionary_accepted": False,
                "masked_contributions_retained": False,
                "raw_masked_aggregate_retained": False,
                "raw_client_values_retained": False,
                "client_identifiers_retained": False,
                "coordinator_result_returned": False,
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
                raise MaskedDPReleaseError(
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
                    dp_query_digest,
                    scope_digest,
                    epsilon_value,
                    _json_text(release),
                    release[
                        "release_digest"
                    ],
                    previous_digest,
                    operation_time.isoformat(),
                ),
            )

            connection.execute("COMMIT")
            return release

        except sqlite3.IntegrityError as error:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise MaskedDPReleaseError(
                "atomic masked DP release failed"
            ) from error
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()
