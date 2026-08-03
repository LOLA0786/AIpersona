"""Cryptographic authorization verification for AIpersona prior updates.

Verification does not consume the permit or mutate the prior. Atomic,
single-use consumption is implemented separately.
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey,
)


PERMIT_SPEC = "aipersona-prior-update-permit/1.0"
TRUST_SPEC = "aipersona-prior-trust-bundle/1.0"
VERIFICATION_SPEC = "aipersona-prior-permit-verification/1.0"

_DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")
_PERMIT_ID_PATTERN = re.compile(r"^permit_[a-zA-Z0-9_-]{8,80}$")
_KEY_ID_PATTERN = re.compile(r"^key_[a-zA-Z0-9_-]{4,80}$")


class PriorAuthorizationError(ValueError):
    """Raised when a prior-update authorization is invalid."""


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")


def canonical_digest(value: Any) -> str:
    return "sha256:" + hashlib.sha256(
        canonical_bytes(value)
    ).hexdigest()


def bytes_digest(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def decode_base64url(value: str) -> bytes:
    try:
        padding = "=" * (-len(value) % 4)
        return base64.urlsafe_b64decode(value + padding)
    except Exception as error:
        raise PriorAuthorizationError(
            "invalid base64url encoding"
        ) from error


def _require_digest(name: str, value: Any) -> str:
    text = str(value)
    if not _DIGEST_PATTERN.fullmatch(text):
        raise PriorAuthorizationError(
            f"{name} must be a lowercase sha256:<64 hex> digest"
        )
    return text


def _parse_timestamp(name: str, value: Any) -> datetime:
    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
    except ValueError as error:
        raise PriorAuthorizationError(
            f"{name} must be an RFC3339 timestamp"
        ) from error

    if parsed.tzinfo is None:
        raise PriorAuthorizationError(
            f"{name} must include a timezone"
        )

    return parsed.astimezone(timezone.utc)


class PriorPermitVerifier:
    """Verify signed permits against a deployment-owned trust bundle."""

    def __init__(
        self,
        *,
        maximum_ttl_seconds: int = 900,
        clock_skew_seconds: int = 30,
    ):
        if maximum_ttl_seconds <= 0:
            raise PriorAuthorizationError(
                "maximum TTL must be positive"
            )

        if clock_skew_seconds < 0:
            raise PriorAuthorizationError(
                "clock skew cannot be negative"
            )

        self.maximum_ttl_seconds = maximum_ttl_seconds
        self.clock_skew_seconds = clock_skew_seconds

    def verify(
        self,
        envelope: dict[str, Any],
        proposal: dict[str, Any],
        trust_bundle: dict[str, Any],
        *,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        now = (
            now.astimezone(timezone.utc)
            if now is not None
            else datetime.now(timezone.utc)
        )

        payload, signature_text = self._validate_envelope(
            envelope
        )
        trusted_keys = self._validate_trust_bundle(
            trust_bundle
        )
        self._validate_payload_shape(payload)
        self._validate_time_window(payload, now)
        self._validate_proposal_binding(
            payload,
            proposal,
        )

        trust_bundle_digest = canonical_digest(
            trust_bundle
        )
        if payload["trust_bundle_digest"] != trust_bundle_digest:
            raise PriorAuthorizationError(
                "permit does not bind the supplied trust bundle"
            )

        key_id = payload["signer_key_id"]
        if key_id not in trusted_keys:
            raise PriorAuthorizationError(
                f"signer key is not trusted: {key_id}"
            )

        key = trusted_keys[key_id]
        public_key_bytes = decode_base64url(
            key["public_key_b64url"]
        )
        signature_bytes = decode_base64url(
            signature_text
        )

        if len(public_key_bytes) != 32:
            raise PriorAuthorizationError(
                "Ed25519 public key must be 32 bytes"
            )

        if len(signature_bytes) != 64:
            raise PriorAuthorizationError(
                "Ed25519 signature must be 64 bytes"
            )

        try:
            Ed25519PublicKey.from_public_bytes(
                public_key_bytes
            ).verify(
                signature_bytes,
                canonical_bytes(payload),
            )
        except InvalidSignature as error:
            raise PriorAuthorizationError(
                "permit signature verification failed"
            ) from error

        receipt = {
            "verification_spec": VERIFICATION_SPEC,
            "verdict": "VERIFIED_ALLOW",
            "permit_id": payload["permit_id"],
            "signer_key_id": key_id,
            "proposal_digest": payload[
                "proposal_digest"
            ],
            "proposed_state_digest": payload[
                "proposed_state_digest"
            ],
            "permit_payload_digest": canonical_digest(
                payload
            ),
            "signature_digest": bytes_digest(
                signature_bytes
            ),
            "trust_bundle_digest": trust_bundle_digest,
            "verified_at": now.isoformat(),
            "execution_authority": (
                "PRIOR_STATE_MUTATION_ONLY"
            ),
            "single_use_consumed": False,
            "mutation_applied": False,
        }
        receipt["verification_receipt_digest"] = (
            canonical_digest(receipt)
        )
        return receipt

    @staticmethod
    def _validate_envelope(
        envelope: dict[str, Any],
    ) -> tuple[dict[str, Any], str]:
        if not isinstance(envelope, dict):
            raise PriorAuthorizationError(
                "permit envelope must be an object"
            )

        allowed = {"payload", "signature"}
        unknown = set(envelope) - allowed
        missing = allowed - set(envelope)

        if unknown:
            raise PriorAuthorizationError(
                "unknown permit envelope fields: "
                + ", ".join(sorted(unknown))
            )

        if missing:
            raise PriorAuthorizationError(
                "missing permit envelope fields: "
                + ", ".join(sorted(missing))
            )

        payload = envelope["payload"]
        signature = envelope["signature"]

        if not isinstance(payload, dict):
            raise PriorAuthorizationError(
                "permit payload must be an object"
            )

        if not isinstance(signature, str):
            raise PriorAuthorizationError(
                "permit signature must be a string"
            )

        return payload, signature

    @staticmethod
    def _validate_trust_bundle(
        trust_bundle: dict[str, Any],
    ) -> dict[str, dict[str, Any]]:
        if not isinstance(trust_bundle, dict):
            raise PriorAuthorizationError(
                "trust bundle must be an object"
            )

        allowed = {"trust_spec", "keys"}
        unknown = set(trust_bundle) - allowed
        missing = allowed - set(trust_bundle)

        if unknown or missing:
            raise PriorAuthorizationError(
                "invalid trust bundle fields"
            )

        if trust_bundle["trust_spec"] != TRUST_SPEC:
            raise PriorAuthorizationError(
                "unsupported trust bundle specification"
            )

        keys = trust_bundle["keys"]
        if not isinstance(keys, list) or not keys:
            raise PriorAuthorizationError(
                "trust bundle requires at least one key"
            )

        trusted: dict[str, dict[str, Any]] = {}

        for index, key in enumerate(keys):
            if not isinstance(key, dict):
                raise PriorAuthorizationError(
                    f"trust key {index} must be an object"
                )

            key_allowed = {
                "key_id",
                "algorithm",
                "public_key_b64url",
                "status",
            }
            if set(key) != key_allowed:
                raise PriorAuthorizationError(
                    f"invalid fields for trust key {index}"
                )

            key_id = str(key["key_id"])
            if not _KEY_ID_PATTERN.fullmatch(key_id):
                raise PriorAuthorizationError(
                    f"invalid key_id: {key_id}"
                )

            if key_id in trusted:
                raise PriorAuthorizationError(
                    f"duplicate trusted key: {key_id}"
                )

            if key["algorithm"] != "Ed25519":
                raise PriorAuthorizationError(
                    f"unsupported key algorithm: {key['algorithm']}"
                )

            if key["status"] != "ACTIVE":
                continue

            trusted[key_id] = key

        if not trusted:
            raise PriorAuthorizationError(
                "trust bundle has no active keys"
            )

        return trusted

    @staticmethod
    def _validate_payload_shape(
        payload: dict[str, Any],
    ) -> None:
        required = {
            "permit_spec",
            "permit_id",
            "decision",
            "issued_at",
            "expires_at",
            "signer_key_id",
            "trust_bundle_digest",
            "prior_id",
            "from_version",
            "from_state_digest",
            "proposal_digest",
            "proposed_state_digest",
            "fidelity_policy_digest",
            "evidence_digests",
        }

        unknown = set(payload) - required
        missing = required - set(payload)

        if unknown:
            raise PriorAuthorizationError(
                "unknown permit payload fields: "
                + ", ".join(sorted(unknown))
            )

        if missing:
            raise PriorAuthorizationError(
                "missing permit payload fields: "
                + ", ".join(sorted(missing))
            )

        if payload["permit_spec"] != PERMIT_SPEC:
            raise PriorAuthorizationError(
                "unsupported permit specification"
            )

        if not _PERMIT_ID_PATTERN.fullmatch(
            str(payload["permit_id"])
        ):
            raise PriorAuthorizationError(
                "invalid permit_id"
            )

        if not _KEY_ID_PATTERN.fullmatch(
            str(payload["signer_key_id"])
        ):
            raise PriorAuthorizationError(
                "invalid signer_key_id"
            )

        if payload["decision"] != "ALLOW":
            raise PriorAuthorizationError(
                "only an ALLOW permit may authorize mutation"
            )

        for field in (
            "trust_bundle_digest",
            "from_state_digest",
            "proposal_digest",
            "proposed_state_digest",
            "fidelity_policy_digest",
        ):
            _require_digest(field, payload[field])

        evidence_digests = payload[
            "evidence_digests"
        ]
        if not isinstance(evidence_digests, list):
            raise PriorAuthorizationError(
                "evidence_digests must be a list"
            )

        if evidence_digests != sorted(
            set(evidence_digests)
        ):
            raise PriorAuthorizationError(
                "evidence_digests must be sorted and unique"
            )

        for digest in evidence_digests:
            _require_digest(
                "evidence_digest",
                digest,
            )

    def _validate_time_window(
        self,
        payload: dict[str, Any],
        now: datetime,
    ) -> None:
        issued_at = _parse_timestamp(
            "issued_at",
            payload["issued_at"],
        )
        expires_at = _parse_timestamp(
            "expires_at",
            payload["expires_at"],
        )

        if expires_at <= issued_at:
            raise PriorAuthorizationError(
                "permit expiry must follow issue time"
            )

        ttl = (
            expires_at - issued_at
        ).total_seconds()
        if ttl > self.maximum_ttl_seconds:
            raise PriorAuthorizationError(
                "permit TTL exceeds the configured maximum"
            )

        skew = timedelta(
            seconds=self.clock_skew_seconds
        )

        if now < issued_at - skew:
            raise PriorAuthorizationError(
                "permit is not yet valid"
            )

        if now >= expires_at + skew:
            raise PriorAuthorizationError(
                "permit has expired"
            )

    @staticmethod
    def _validate_proposal_binding(
        payload: dict[str, Any],
        proposal: dict[str, Any],
    ) -> None:
        if proposal.get("status") != (
            "READY_FOR_PRIVATEVAULT_REVIEW"
        ):
            raise PriorAuthorizationError(
                "proposal is not ready for authorization"
            )

        proposed_state = proposal.get(
            "proposed_state"
        )
        if not isinstance(proposed_state, dict):
            raise PriorAuthorizationError(
                "proposal has no proposed state"
            )

        expected = {
            "prior_id": proposal["prior_id"],
            "from_version": proposal["from_version"],
            "from_state_digest": proposal[
                "from_state_digest"
            ],
            "proposal_digest": proposal[
                "proposal_digest"
            ],
            "proposed_state_digest": (
                proposed_state["state_digest"]
            ),
            "fidelity_policy_digest": proposal[
                "fidelity_policy_digest"
            ],
            "evidence_digests": sorted(
                proposal[
                    "included_evidence_digests"
                ]
            ),
        }

        for field, expected_value in expected.items():
            if payload[field] != expected_value:
                raise PriorAuthorizationError(
                    f"permit does not bind proposal field: {field}"
                )
