"""Executable reference protocol for masked cross-client aggregation.

This protocol demonstrates signed pairwise masking, commitment verification
and dropout correction. It is not claimed as production-grade secure
aggregation until independently reviewed and deployed across separate trust
domains with authenticated key exchange and range proofs.
"""

from __future__ import annotations

import json
import math
import re
from statistics import mean
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from src.math_stack.prior_authorization import (
    canonical_bytes,
    canonical_digest,
    decode_base64url,
)


SESSION_SPEC = "aipersona-masked-aggregation-session/1.0"
CONTRIBUTION_SPEC = "aipersona-masked-contribution/1.0"
REVEAL_SPEC = "aipersona-dropout-mask-reveal/1.0"
RESULT_SPEC = "aipersona-masked-aggregate-result/1.0"

# Large Mersenne prime. Encoded values and masks operate modulo this field.
FIELD_MODULUS = (2**127) - 1

_CLIENT_PATTERN = re.compile(r"^client:[a-f0-9]{16,64}$")
_KEY_PATTERN = re.compile(r"^key_[a-zA-Z0-9_-]{4,80}$")
_SESSION_PATTERN = re.compile(r"^agg_[a-zA-Z0-9_-]{8,80}$")
_DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")


class MaskedAggregationError(ValueError):
    """Raised when masked aggregation verification fails."""


def _b64url(value: bytes) -> str:
    import base64

    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


def _require_digest(name: str, value: Any) -> str:
    text = str(value)
    if not _DIGEST_PATTERN.fullmatch(text):
        raise MaskedAggregationError(
            f"{name} must be a lowercase sha256 digest"
        )
    return text


def pair_id(
    first_client: str,
    second_client: str,
) -> str:
    if first_client == second_client:
        raise MaskedAggregationError(
            "a mask pair requires two different clients"
        )

    left, right = sorted(
        (first_client, second_client)
    )
    return canonical_digest(
        {
            "left_client": left,
            "right_client": right,
        }
    )


def mask_commitment(
    *,
    session_id: str,
    query_digest: str,
    first_client: str,
    second_client: str,
    mask: int,
) -> str:
    if not 0 <= int(mask) < FIELD_MODULUS:
        raise MaskedAggregationError(
            "pairwise mask is outside the field"
        )

    left, right = sorted(
        (first_client, second_client)
    )
    return canonical_digest(
        {
            "session_id": session_id,
            "query_digest": query_digest,
            "left_client": left,
            "right_client": right,
            "mask": str(int(mask)),
        }
    )


def _verify_signature(
    *,
    payload: dict[str, Any],
    signature_text: str,
    public_key_text: str,
) -> str:
    signature = decode_base64url(
        signature_text
    )
    public_key = decode_base64url(
        public_key_text
    )

    if len(signature) != 64:
        raise MaskedAggregationError(
            "Ed25519 signature must be 64 bytes"
        )

    if len(public_key) != 32:
        raise MaskedAggregationError(
            "Ed25519 public key must be 32 bytes"
        )

    try:
        Ed25519PublicKey.from_public_bytes(
            public_key
        ).verify(
            signature,
            canonical_bytes(payload),
        )
    except InvalidSignature as error:
        raise MaskedAggregationError(
            "signed protocol message is invalid"
        ) from error

    return canonical_digest(
        {
            "payload_digest": canonical_digest(
                payload
            ),
            "signature": signature_text,
        }
    )


def validate_session(
    session: dict[str, Any],
) -> dict[str, Any]:
    required = {
        "session_spec",
        "session_id",
        "query_digest",
        "participants",
        "pairwise_mask_commitments",
        "minimum_survivors",
        "fixed_point_scale",
        "lower",
        "upper",
        "field_modulus",
    }

    if not isinstance(session, dict):
        raise MaskedAggregationError(
            "session must be an object"
        )

    if set(session) != required:
        raise MaskedAggregationError(
            "session has invalid fields"
        )

    if session["session_spec"] != SESSION_SPEC:
        raise MaskedAggregationError(
            "unsupported aggregation session specification"
        )

    if not _SESSION_PATTERN.fullmatch(
        str(session["session_id"])
    ):
        raise MaskedAggregationError(
            "invalid aggregation session_id"
        )

    _require_digest(
        "query_digest",
        session["query_digest"],
    )

    if int(session["field_modulus"]) != FIELD_MODULUS:
        raise MaskedAggregationError(
            "unsupported aggregation field"
        )

    scale = int(session["fixed_point_scale"])
    if scale <= 0:
        raise MaskedAggregationError(
            "fixed_point_scale must be positive"
        )

    lower = float(session["lower"])
    upper = float(session["upper"])
    if (
        not math.isfinite(lower)
        or not math.isfinite(upper)
        or lower >= upper
    ):
        raise MaskedAggregationError(
            "invalid aggregation bounds"
        )

    participants_raw = session["participants"]
    if (
        not isinstance(participants_raw, list)
        or len(participants_raw) < 3
    ):
        raise MaskedAggregationError(
            "session requires at least three participants"
        )

    participants: dict[str, dict[str, Any]] = {}

    for item in participants_raw:
        if not isinstance(item, dict):
            raise MaskedAggregationError(
                "participant must be an object"
            )

        if set(item) != {
            "client_scope_id",
            "signing_key_id",
            "signing_public_key_b64url",
        }:
            raise MaskedAggregationError(
                "participant has invalid fields"
            )

        client_id = str(
            item["client_scope_id"]
        )
        key_id = str(
            item["signing_key_id"]
        )

        if not _CLIENT_PATTERN.fullmatch(
            client_id
        ):
            raise MaskedAggregationError(
                "participant client ID is not pseudonymous"
            )

        if not _KEY_PATTERN.fullmatch(key_id):
            raise MaskedAggregationError(
                "invalid participant signing key ID"
            )

        if client_id in participants:
            raise MaskedAggregationError(
                "duplicate aggregation participant"
            )

        public_key = decode_base64url(
            str(
                item[
                    "signing_public_key_b64url"
                ]
            )
        )
        if len(public_key) != 32:
            raise MaskedAggregationError(
                "participant public key must be 32 bytes"
            )

        participants[client_id] = item

    if participants_raw != sorted(
        participants_raw,
        key=lambda item: item["client_scope_id"],
    ):
        raise MaskedAggregationError(
            "participants must be sorted by client_scope_id"
        )

    minimum_survivors = int(
        session["minimum_survivors"]
    )
    if not (
        3
        <= minimum_survivors
        <= len(participants)
    ):
        raise MaskedAggregationError(
            "invalid minimum_survivors"
        )

    commitments = session[
        "pairwise_mask_commitments"
    ]
    if not isinstance(commitments, dict):
        raise MaskedAggregationError(
            "pairwise commitments must be an object"
        )

    client_ids = sorted(participants)
    expected_pairs = {
        pair_id(client_ids[left], client_ids[right])
        for left in range(len(client_ids))
        for right in range(left + 1, len(client_ids))
    }

    if set(commitments) != expected_pairs:
        raise MaskedAggregationError(
            "session does not contain exactly one "
            "commitment for every participant pair"
        )

    for commitment in commitments.values():
        _require_digest(
            "mask_commitment",
            commitment,
        )

    return {
        "participants": participants,
        "client_ids": client_ids,
        "session_digest": canonical_digest(
            session
        ),
        "scale": scale,
        "lower": lower,
        "upper": upper,
        "minimum_survivors": minimum_survivors,
        "commitments": commitments,
    }


def create_masked_contribution(
    session: dict[str, Any],
    *,
    client_scope_id: str,
    value: float,
    pairwise_masks: dict[str, int],
    signing_private_key: Ed25519PrivateKey,
) -> dict[str, Any]:
    """Client-side creation of one signed masked contribution."""

    validated = validate_session(session)
    participants = validated["participants"]

    if client_scope_id not in participants:
        raise MaskedAggregationError(
            "client is not part of this session"
        )

    numeric_value = float(value)
    if not math.isfinite(numeric_value):
        raise MaskedAggregationError(
            "client value must be finite"
        )

    bounded_value = max(
        validated["lower"],
        min(validated["upper"], numeric_value),
    )
    encoded_value = round(
        (
            bounded_value
            - validated["lower"]
        )
        * validated["scale"]
    )

    peers = set(validated["client_ids"]) - {
        client_scope_id
    }
    if set(pairwise_masks) != peers:
        raise MaskedAggregationError(
            "client must supply one mask for every peer"
        )

    masked_value = encoded_value

    for peer_id in sorted(peers):
        mask = int(pairwise_masks[peer_id])
        commitment_key = pair_id(
            client_scope_id,
            peer_id,
        )
        expected_commitment = (
            validated["commitments"][
                commitment_key
            ]
        )
        actual_commitment = mask_commitment(
            session_id=session["session_id"],
            query_digest=session[
                "query_digest"
            ],
            first_client=client_scope_id,
            second_client=peer_id,
            mask=mask,
        )

        if actual_commitment != expected_commitment:
            raise MaskedAggregationError(
                "pairwise mask does not match session commitment"
            )

        if client_scope_id < peer_id:
            masked_value += mask
        else:
            masked_value -= mask

        masked_value %= FIELD_MODULUS

    participant = participants[
        client_scope_id
    ]
    payload = {
        "contribution_spec": CONTRIBUTION_SPEC,
        "session_id": session["session_id"],
        "session_digest": validated[
            "session_digest"
        ],
        "query_digest": session[
            "query_digest"
        ],
        "client_scope_id": client_scope_id,
        "signing_key_id": participant[
            "signing_key_id"
        ],
        "masked_value": str(masked_value),
    }
    signature = signing_private_key.sign(
        canonical_bytes(payload)
    )

    return {
        "payload": payload,
        "signature": _b64url(signature),
    }


def create_dropout_reveal(
    session: dict[str, Any],
    *,
    survivor_client_id: str,
    dropped_client_id: str,
    pairwise_mask: int,
    signing_private_key: Ed25519PrivateKey,
) -> dict[str, Any]:
    """Reveal only a survivor/dropout pair mask."""

    validated = validate_session(session)
    participants = validated["participants"]

    if survivor_client_id == dropped_client_id:
        raise MaskedAggregationError(
            "dropout reveal requires two clients"
        )

    if (
        survivor_client_id not in participants
        or dropped_client_id not in participants
    ):
        raise MaskedAggregationError(
            "dropout reveal references unknown participant"
        )

    commitment_key = pair_id(
        survivor_client_id,
        dropped_client_id,
    )
    actual_commitment = mask_commitment(
        session_id=session["session_id"],
        query_digest=session["query_digest"],
        first_client=survivor_client_id,
        second_client=dropped_client_id,
        mask=int(pairwise_mask),
    )

    if (
        actual_commitment
        != validated["commitments"][
            commitment_key
        ]
    ):
        raise MaskedAggregationError(
            "dropout mask does not match commitment"
        )

    participant = participants[
        survivor_client_id
    ]
    payload = {
        "reveal_spec": REVEAL_SPEC,
        "session_id": session["session_id"],
        "session_digest": validated[
            "session_digest"
        ],
        "query_digest": session[
            "query_digest"
        ],
        "survivor_client_id": (
            survivor_client_id
        ),
        "dropped_client_id": (
            dropped_client_id
        ),
        "pair_id": commitment_key,
        "mask": str(int(pairwise_mask)),
        "signing_key_id": participant[
            "signing_key_id"
        ],
    }
    signature = signing_private_key.sign(
        canonical_bytes(payload)
    )
    return {
        "payload": payload,
        "signature": _b64url(signature),
    }


class MaskedAggregationCoordinator:
    """Verify and aggregate masked protocol messages."""

    def aggregate(
        self,
        session: dict[str, Any],
        contributions: list[dict[str, Any]],
        *,
        dropout_reveals: list[
            dict[str, Any]
        ] | None = None,
    ) -> dict[str, Any]:
        validated = validate_session(session)
        participants = validated["participants"]

        survivors: dict[
            str,
            dict[str, Any],
        ] = {}

        contribution_digests: list[str] = []

        for envelope in contributions:
            payload, signature = (
                self._validate_envelope(
                    envelope,
                    expected_payload_fields={
                        "contribution_spec",
                        "session_id",
                        "session_digest",
                        "query_digest",
                        "client_scope_id",
                        "signing_key_id",
                        "masked_value",
                    },
                )
            )

            if (
                payload["contribution_spec"]
                != CONTRIBUTION_SPEC
            ):
                raise MaskedAggregationError(
                    "unsupported contribution specification"
                )

            client_id = str(
                payload["client_scope_id"]
            )
            if client_id not in participants:
                raise MaskedAggregationError(
                    "contribution comes from unknown participant"
                )

            if client_id in survivors:
                raise MaskedAggregationError(
                    "duplicate client contribution"
                )

            participant = participants[
                client_id
            ]
            self._validate_common_binding(
                payload,
                session,
                validated,
            )

            if (
                payload["signing_key_id"]
                != participant[
                    "signing_key_id"
                ]
            ):
                raise MaskedAggregationError(
                    "contribution signing key mismatch"
                )

            try:
                masked_value = int(
                    payload["masked_value"]
                )
            except ValueError as error:
                raise MaskedAggregationError(
                    "masked value must be an integer"
                ) from error

            if not (
                0
                <= masked_value
                < FIELD_MODULUS
            ):
                raise MaskedAggregationError(
                    "masked value is outside the field"
                )

            verification_digest = (
                _verify_signature(
                    payload=payload,
                    signature_text=signature,
                    public_key_text=participant[
                        "signing_public_key_b64url"
                    ],
                )
            )

            survivors[client_id] = {
                "masked_value": masked_value,
                "verification_digest": (
                    verification_digest
                ),
            }
            contribution_digests.append(
                canonical_digest(envelope)
            )

        if (
            len(survivors)
            < validated["minimum_survivors"]
        ):
            raise MaskedAggregationError(
                "surviving contribution count is below threshold"
            )

        survivor_ids = sorted(survivors)
        dropped_ids = sorted(
            set(validated["client_ids"])
            - set(survivor_ids)
        )

        required_reveals = {
            (
                survivor_id,
                dropped_id,
            )
            for survivor_id in survivor_ids
            for dropped_id in dropped_ids
        }
        supplied_reveals: dict[
            tuple[str, str],
            int,
        ] = {}
        reveal_digests: list[str] = []

        for envelope in dropout_reveals or []:
            payload, signature = (
                self._validate_envelope(
                    envelope,
                    expected_payload_fields={
                        "reveal_spec",
                        "session_id",
                        "session_digest",
                        "query_digest",
                        "survivor_client_id",
                        "dropped_client_id",
                        "pair_id",
                        "mask",
                        "signing_key_id",
                    },
                )
            )

            if payload["reveal_spec"] != REVEAL_SPEC:
                raise MaskedAggregationError(
                    "unsupported reveal specification"
                )

            self._validate_common_binding(
                payload,
                session,
                validated,
            )

            survivor_id = str(
                payload["survivor_client_id"]
            )
            dropped_id = str(
                payload["dropped_client_id"]
            )
            reveal_key = (
                survivor_id,
                dropped_id,
            )

            if reveal_key not in required_reveals:
                raise MaskedAggregationError(
                    "unexpected dropout reveal"
                )

            if reveal_key in supplied_reveals:
                raise MaskedAggregationError(
                    "duplicate dropout reveal"
                )

            participant = participants[
                survivor_id
            ]
            if (
                payload["signing_key_id"]
                != participant[
                    "signing_key_id"
                ]
            ):
                raise MaskedAggregationError(
                    "dropout reveal signing key mismatch"
                )

            expected_pair_id = pair_id(
                survivor_id,
                dropped_id,
            )
            if payload["pair_id"] != expected_pair_id:
                raise MaskedAggregationError(
                    "dropout reveal pair ID mismatch"
                )

            try:
                mask = int(payload["mask"])
            except ValueError as error:
                raise MaskedAggregationError(
                    "dropout mask must be an integer"
                ) from error

            if not 0 <= mask < FIELD_MODULUS:
                raise MaskedAggregationError(
                    "dropout mask is outside the field"
                )

            actual_commitment = mask_commitment(
                session_id=session[
                    "session_id"
                ],
                query_digest=session[
                    "query_digest"
                ],
                first_client=survivor_id,
                second_client=dropped_id,
                mask=mask,
            )
            if (
                actual_commitment
                != validated["commitments"][
                    expected_pair_id
                ]
            ):
                raise MaskedAggregationError(
                    "dropout reveal violates mask commitment"
                )

            _verify_signature(
                payload=payload,
                signature_text=signature,
                public_key_text=participant[
                    "signing_public_key_b64url"
                ],
            )
            supplied_reveals[
                reveal_key
            ] = mask
            reveal_digests.append(
                canonical_digest(envelope)
            )

        if set(supplied_reveals) != required_reveals:
            missing = (
                required_reveals
                - set(supplied_reveals)
            )
            raise MaskedAggregationError(
                f"missing {len(missing)} required "
                "dropout mask reveals"
            )

        aggregate_field_value = (
            sum(
                row["masked_value"]
                for row in survivors.values()
            )
            % FIELD_MODULUS
        )

        # Remove masks that no longer cancel because one peer dropped.
        for (
            survivor_id,
            dropped_id,
        ), mask in supplied_reveals.items():
            if survivor_id < dropped_id:
                aggregate_field_value -= mask
            else:
                aggregate_field_value += mask
            aggregate_field_value %= FIELD_MODULUS

        maximum_encoded_total = (
            len(survivors)
            * round(
                (
                    validated["upper"]
                    - validated["lower"]
                )
                * validated["scale"]
            )
        )
        if (
            aggregate_field_value
            > maximum_encoded_total
        ):
            raise MaskedAggregationError(
                "reconstructed aggregate is outside "
                "the declared bounded range"
            )

        decoded_sum = (
            len(survivors)
            * validated["lower"]
            + aggregate_field_value
            / validated["scale"]
        )
        decoded_mean = (
            decoded_sum / len(survivors)
        )

        result = {
            "result_spec": RESULT_SPEC,
            "session_id": session["session_id"],
            "session_digest": validated[
                "session_digest"
            ],
            "query_digest": session[
                "query_digest"
            ],
            "survivor_count": len(survivors),
            "dropout_count": len(dropped_ids),
            "survivor_set_digest": canonical_digest(
                survivor_ids
            ),
            "dropout_set_digest": canonical_digest(
                dropped_ids
            ),
            "contribution_set_digest": (
                canonical_digest(
                    sorted(
                        contribution_digests
                    )
                )
            ),
            "dropout_reveal_set_digest": (
                canonical_digest(
                    sorted(reveal_digests)
                )
            ),
            "aggregate_sum": decoded_sum,
            "aggregate_mean": decoded_mean,
            "fixed_point_scale": validated[
                "scale"
            ],
            "pairwise_mask_cancellation": (
                "VERIFIED"
            ),
            "dropout_commitments": "VERIFIED",
            "contribution_signatures": "VERIFIED",
            "individual_values_released": False,
            "client_identifiers_in_result": False,
            "protocol_status": (
                "EXECUTABLE_REFERENCE_PROTOCOL"
            ),
            "production_security_status": (
                "NOT_CLAIMED"
            ),
            "known_missing_controls": [
                "authenticated pairwise key agreement",
                "threshold secret sharing of self masks",
                "zero-knowledge contribution range proofs",
                "malicious-client collusion analysis",
                "independent cryptographic review",
                "deployment across separate client trust domains",
            ],
        }
        result["result_digest"] = (
            canonical_digest(result)
        )
        return result

    @staticmethod
    def _validate_envelope(
        envelope: dict[str, Any],
        *,
        expected_payload_fields: set[str],
    ) -> tuple[dict[str, Any], str]:
        if not isinstance(envelope, dict):
            raise MaskedAggregationError(
                "signed envelope must be an object"
            )

        if set(envelope) != {
            "payload",
            "signature",
        }:
            raise MaskedAggregationError(
                "signed envelope has invalid fields"
            )

        payload = envelope["payload"]
        signature = envelope["signature"]

        if not isinstance(payload, dict):
            raise MaskedAggregationError(
                "signed payload must be an object"
            )

        if set(payload) != expected_payload_fields:
            raise MaskedAggregationError(
                "signed payload has invalid fields"
            )

        if not isinstance(signature, str):
            raise MaskedAggregationError(
                "signature must be a string"
            )

        return payload, signature

    @staticmethod
    def _validate_common_binding(
        payload: dict[str, Any],
        session: dict[str, Any],
        validated: dict[str, Any],
    ) -> None:
        if (
            payload["session_id"]
            != session["session_id"]
        ):
            raise MaskedAggregationError(
                "message session_id mismatch"
            )

        if (
            payload["session_digest"]
            != validated["session_digest"]
        ):
            raise MaskedAggregationError(
                "message session digest mismatch"
            )

        if (
            payload["query_digest"]
            != session["query_digest"]
        ):
            raise MaskedAggregationError(
                "message query digest mismatch"
            )
