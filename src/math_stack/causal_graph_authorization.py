"""Exact-binding authorization for causal graph registration.

A valid permit authorizes only registration of one exact candidate graph
for sensitivity review. It never authorizes:

* a causal-identification claim;
* a commercial forecast;
* production use;
* automatic mutation;
* execution by a model.
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from typing import Any

from cryptography.exceptions import (
    InvalidSignature,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey,
)

from .constrained_causal_discovery import (
    DiscoveryProposal,
)
from .prior_authorization import (
    canonical_bytes,
    canonical_digest,
    decode_base64url,
)


GRAPH_PERMIT_SPEC = (
    "aipersona-causal-graph-registration-permit/1.0"
)
GRAPH_TRUST_SPEC = (
    "aipersona-causal-graph-trust-bundle/1.0"
)
GRAPH_VERIFICATION_SPEC = (
    "aipersona-causal-graph-permit-verification/1.0"
)
REGISTER_ACTION = (
    "REGISTER_FOR_SENSITIVITY_REVIEW"
)
MAXIMUM_PERMIT_TTL_SECONDS = 900

_PERMIT_PATTERN = re.compile(
    r"^permit_[a-zA-Z0-9_-]{8,80}$"
)
_KEY_PATTERN = re.compile(
    r"^key_[a-zA-Z0-9_-]{4,80}$"
)
_TRUST_PATTERN = re.compile(
    r"^trust_[a-zA-Z0-9_-]{4,80}$"
)
_DIGEST_PATTERN = re.compile(
    r"^sha256:[a-f0-9]{64}$"
)

_PAYLOAD_FIELDS = {
    "permit_spec",
    "permit_id",
    "decision",
    "action",
    "proposal_digest",
    "candidate_graph_digest",
    "graph_id",
    "graph_version",
    "dataset_digest",
    "constraints_digest",
    "evidence_source",
    "policy_digest",
    "trust_bundle_digest",
    "signing_key_id",
    "issued_at",
    "expires_at",
}

_CREDENTIAL_SHAPED_NAMES = {
    "api_key",
    "apikey",
    "password",
    "secret",
    "client_secret",
    "credential",
    "credentials",
    "private_key",
    "access_token",
    "refresh_token",
    "bearer_token",
}


class CausalGraphAuthorizationError(
    ValueError
):
    """Raised when a graph permit fails closed."""


def _reject_credential_shaped_fields(
    value: Any,
    *,
    path: str = "$",
) -> None:
    if isinstance(value, dict):
        for key, nested in value.items():
            normalized = str(key).lower()
            if normalized in _CREDENTIAL_SHAPED_NAMES:
                raise CausalGraphAuthorizationError(
                    f"credential-shaped field rejected at "
                    f"{path}.{key}"
                )
            _reject_credential_shaped_fields(
                nested,
                path=f"{path}.{key}",
            )

    elif isinstance(value, list):
        for index, nested in enumerate(value):
            _reject_credential_shaped_fields(
                nested,
                path=f"{path}[{index}]",
            )


def _require_digest(
    field_name: str,
    value: Any,
) -> str:
    text = str(value)
    if not _DIGEST_PATTERN.fullmatch(text):
        raise CausalGraphAuthorizationError(
            f"invalid {field_name}"
        )
    return text


def _parse_timestamp(
    field_name: str,
    value: Any,
) -> datetime:
    if not isinstance(value, str):
        raise CausalGraphAuthorizationError(
            f"{field_name} must be an RFC3339 string"
        )

    try:
        parsed = datetime.fromisoformat(
            value.removesuffix("Z") + (
                "+00:00"
                if value.endswith("Z")
                else ""
            )
        )
    except ValueError as error:
        raise CausalGraphAuthorizationError(
            f"invalid {field_name}"
        ) from error

    if parsed.tzinfo is None:
        raise CausalGraphAuthorizationError(
            f"{field_name} must include a timezone"
        )

    return parsed.astimezone(timezone.utc)


def _validate_trust_bundle(
    trust_bundle: dict[str, Any],
) -> tuple[
    dict[str, dict[str, Any]],
    str,
]:
    if not isinstance(trust_bundle, dict):
        raise CausalGraphAuthorizationError(
            "trust bundle must be an object"
        )

    if set(trust_bundle) != {
        "trust_spec",
        "bundle_id",
        "keys",
    }:
        raise CausalGraphAuthorizationError(
            "trust bundle has invalid fields"
        )

    if (
        trust_bundle["trust_spec"]
        != GRAPH_TRUST_SPEC
    ):
        raise CausalGraphAuthorizationError(
            "unsupported trust specification"
        )

    if not _TRUST_PATTERN.fullmatch(
        str(trust_bundle["bundle_id"])
    ):
        raise CausalGraphAuthorizationError(
            "invalid trust bundle ID"
        )

    keys_raw = trust_bundle["keys"]
    if (
        not isinstance(keys_raw, list)
        or not keys_raw
    ):
        raise CausalGraphAuthorizationError(
            "trust bundle requires at least one key"
        )

    keys: dict[
        str,
        dict[str, Any],
    ] = {}

    for item in keys_raw:
        if (
            not isinstance(item, dict)
            or set(item) != {
                "key_id",
                "algorithm",
                "public_key_b64url",
                "status",
                "allowed_actions",
            }
        ):
            raise CausalGraphAuthorizationError(
                "trust key has invalid fields"
            )

        key_id = str(item["key_id"])
        if not _KEY_PATTERN.fullmatch(key_id):
            raise CausalGraphAuthorizationError(
                "invalid trust key ID"
            )

        if key_id in keys:
            raise CausalGraphAuthorizationError(
                "duplicate trust key"
            )

        if item["algorithm"] != "ED25519":
            raise CausalGraphAuthorizationError(
                "unsupported trust-key algorithm"
            )

        public_key = decode_base64url(
            str(item["public_key_b64url"])
        )
        if len(public_key) != 32:
            raise CausalGraphAuthorizationError(
                "Ed25519 public key must be 32 bytes"
            )

        allowed_actions = item[
            "allowed_actions"
        ]
        if (
            not isinstance(
                allowed_actions,
                list,
            )
            or not allowed_actions
            or allowed_actions
            != sorted(set(allowed_actions))
        ):
            raise CausalGraphAuthorizationError(
                "allowed_actions must be "
                "non-empty, unique, and sorted"
            )

        keys[key_id] = item

    if keys_raw != sorted(
        keys_raw,
        key=lambda item: item["key_id"],
    ):
        raise CausalGraphAuthorizationError(
            "trust keys must be sorted by key_id"
        )

    return (
        keys,
        canonical_digest(trust_bundle),
    )


class CausalGraphPermitVerifier:
    def verify(
        self,
        *,
        envelope: dict[str, Any],
        proposal: DiscoveryProposal,
        trust_bundle: dict[str, Any],
        now: datetime | None = None,
    ) -> dict[str, Any]:
        if not isinstance(
            proposal,
            DiscoveryProposal,
        ):
            raise CausalGraphAuthorizationError(
                "proposal must be a DiscoveryProposal"
            )

        _reject_credential_shaped_fields(
            envelope
        )
        _reject_credential_shaped_fields(
            trust_bundle
        )

        if (
            not isinstance(envelope, dict)
            or set(envelope) != {
                "payload",
                "signature_b64url",
            }
        ):
            raise CausalGraphAuthorizationError(
                "permit envelope has invalid fields"
            )

        payload = envelope["payload"]
        if (
            not isinstance(payload, dict)
            or set(payload) != _PAYLOAD_FIELDS
        ):
            raise CausalGraphAuthorizationError(
                "permit payload has invalid fields"
            )

        if (
            payload["permit_spec"]
            != GRAPH_PERMIT_SPEC
        ):
            raise CausalGraphAuthorizationError(
                "unsupported permit specification"
            )

        permit_id = str(
            payload["permit_id"]
        )
        if not _PERMIT_PATTERN.fullmatch(
            permit_id
        ):
            raise CausalGraphAuthorizationError(
                "invalid permit_id"
            )

        if payload["decision"] != "ALLOW":
            raise CausalGraphAuthorizationError(
                "only an ALLOW decision can authorize registration"
            )

        if payload["action"] != REGISTER_ACTION:
            raise CausalGraphAuthorizationError(
                "permit action cannot authorize "
                "causal or commercial claims"
            )

        for field_name in (
            "proposal_digest",
            "candidate_graph_digest",
            "dataset_digest",
            "constraints_digest",
            "policy_digest",
            "trust_bundle_digest",
        ):
            _require_digest(
                field_name,
                payload[field_name],
            )

        keys, actual_trust_digest = (
            _validate_trust_bundle(
                trust_bundle
            )
        )

        if (
            payload["trust_bundle_digest"]
            != actual_trust_digest
        ):
            raise CausalGraphAuthorizationError(
                "trust bundle substitution detected"
            )

        signing_key_id = str(
            payload["signing_key_id"]
        )
        key_record = keys.get(
            signing_key_id
        )
        if key_record is None:
            raise CausalGraphAuthorizationError(
                "permit signer is not trusted"
            )

        if key_record["status"] != "ACTIVE":
            raise CausalGraphAuthorizationError(
                "permit signer is not active"
            )

        if (
            REGISTER_ACTION
            not in key_record[
                "allowed_actions"
            ]
        ):
            raise CausalGraphAuthorizationError(
                "signer is not allowed to register graphs"
            )

        issued_at = _parse_timestamp(
            "issued_at",
            payload["issued_at"],
        )
        expires_at = _parse_timestamp(
            "expires_at",
            payload["expires_at"],
        )

        if expires_at <= issued_at:
            raise CausalGraphAuthorizationError(
                "permit expiry must follow issuance"
            )

        ttl_seconds = (
            expires_at - issued_at
        ).total_seconds()
        if (
            ttl_seconds
            > MAXIMUM_PERMIT_TTL_SECONDS
        ):
            raise CausalGraphAuthorizationError(
                "permit TTL exceeds maximum"
            )

        verification_time = (
            now
            if now is not None
            else datetime.now(timezone.utc)
        )
        if verification_time.tzinfo is None:
            raise CausalGraphAuthorizationError(
                "verification time must include timezone"
            )
        verification_time = (
            verification_time.astimezone(
                timezone.utc
            )
        )

        if verification_time < issued_at:
            raise CausalGraphAuthorizationError(
                "permit is not yet valid"
            )

        if verification_time >= expires_at:
            raise CausalGraphAuthorizationError(
                "permit is expired"
            )

        try:
            signature = decode_base64url(
                str(
                    envelope[
                        "signature_b64url"
                    ]
                )
            )
        except ValueError as error:
            raise CausalGraphAuthorizationError(
                "invalid permit signature encoding"
            ) from error

        if len(signature) != 64:
            raise CausalGraphAuthorizationError(
                "Ed25519 signature must be 64 bytes"
            )

        public_key_bytes = decode_base64url(
            str(
                key_record[
                    "public_key_b64url"
                ]
            )
        )

        try:
            Ed25519PublicKey.from_public_bytes(
                public_key_bytes
            ).verify(
                signature,
                canonical_bytes(payload),
            )
        except InvalidSignature as error:
            raise CausalGraphAuthorizationError(
                "permit signature verification failed"
            ) from error

        graph = proposal.candidate_graph

        exact_bindings = {
            "proposal_digest": (
                proposal.proposal_digest
            ),
            "candidate_graph_digest": (
                graph.graph_digest
            ),
            "graph_id": graph.graph_id,
            "graph_version": graph.version,
            "dataset_digest": (
                proposal.dataset_digest
            ),
            "constraints_digest": (
                proposal.constraints_digest
            ),
            "evidence_source": (
                proposal.evidence_source.value
            ),
        }

        for field_name, expected in (
            exact_bindings.items()
        ):
            if payload[field_name] != expected:
                raise CausalGraphAuthorizationError(
                    f"permit {field_name} binding mismatch"
                )

        permit_digest = canonical_digest(
            payload
        )
        signature_digest = (
            "sha256:"
            + hashlib.sha256(
                signature
            ).hexdigest()
        )

        receipt = {
            "verification_spec": (
                GRAPH_VERIFICATION_SPEC
            ),
            "verification_status": "VERIFIED",
            "permit_id": permit_id,
            "permit_digest": permit_digest,
            "signature_digest": (
                signature_digest
            ),
            "signing_key_id": signing_key_id,
            "trust_bundle_digest": (
                actual_trust_digest
            ),
            "action": REGISTER_ACTION,
            "proposal_digest": (
                proposal.proposal_digest
            ),
            "candidate_graph_digest": (
                graph.graph_digest
            ),
            "policy_digest": (
                payload["policy_digest"]
            ),
            "verified_at": (
                verification_time.isoformat()
            ),
            "registration_scope": (
                "SENSITIVITY_REVIEW_ONLY"
            ),
            "causal_claim_authorized": False,
            "commercial_forecast_authorized": False,
            "production_use_authorized": False,
            "model_execution_authority": "NONE",
            "single_use_consumed": False,
            "mutation_applied": False,
            "retryable": False,
        }
        receipt["receipt_digest"] = (
            canonical_digest(receipt)
        )
        return receipt
