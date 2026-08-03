"""Governed observed-outcome evidence for AIpersona.

This module validates evidence quality and computes mathematical fidelity
weights. It does not authorize a shared-prior update. PrivateVault
authorization remains a separate mandatory control.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any


EVIDENCE_CONTRACT_VERSION = "aipersona-observed-evidence/1.0"

_DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")
_CLIENT_SCOPE_PATTERN = re.compile(r"^client:[a-f0-9]{16,64}$")
_EVIDENCE_ID_PATTERN = re.compile(r"^ev_[a-zA-Z0-9_-]{8,80}$")

ALLOWED_STRATUM_FIELDS = frozenset(
    {
        "state",
        "city_tier",
        "primary_language",
        "income_band",
        "family_structure",
    }
)


class EvidenceContractError(ValueError):
    """Raised when outcome evidence violates its governed contract."""


class EvidenceDesign(str, Enum):
    RANDOMIZED_PILOT = "randomized_pilot"
    SEQUENTIAL_RANDOMIZED = "sequential_randomized"
    OBSERVATIONAL_ADJUSTED = "observational_adjusted"
    OBSERVATIONAL_UNADJUSTED = "observational_unadjusted"
    SYNTHETIC = "synthetic"


class EvidenceVerdict(str, Enum):
    ELIGIBLE_PENDING_PRIVATEVAULT = "ELIGIBLE_PENDING_PRIVATEVAULT"
    REQUIRE_CAUSAL_AND_HUMAN_REVIEW = "REQUIRE_CAUSAL_AND_HUMAN_REVIEW"
    BLOCK_SHARED_PRIOR_UPDATE = "BLOCK_SHARED_PRIOR_UPDATE"
    BLOCK_REAL_PRIOR_UPDATE = "BLOCK_REAL_PRIOR_UPDATE"


def canonical_digest(value: Any) -> str:
    encoded = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _validate_digest(name: str, value: str | None, *, required: bool) -> None:
    if value is None:
        if required:
            raise EvidenceContractError(f"{name} is required")
        return

    if not _DIGEST_PATTERN.fullmatch(value):
        raise EvidenceContractError(
            f"{name} must be a lowercase sha256:<64 hex> digest"
        )


def _validate_timestamp(value: str) -> None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise EvidenceContractError(
            "collected_at must be an RFC3339 timestamp"
        ) from error

    if parsed.tzinfo is None:
        raise EvidenceContractError(
            "collected_at must include an explicit timezone"
        )


@dataclass(frozen=True)
class FidelityPolicy:
    """Versioned policy for fractional-likelihood evidence weighting."""

    version: str = "aipersona-fidelity-policy/1.0"
    weights: tuple[tuple[EvidenceDesign, float], ...] = (
        (EvidenceDesign.RANDOMIZED_PILOT, 1.00),
        (EvidenceDesign.SEQUENTIAL_RANDOMIZED, 0.85),
        (EvidenceDesign.OBSERVATIONAL_ADJUSTED, 0.45),
        (EvidenceDesign.OBSERVATIONAL_UNADJUSTED, 0.10),
        (EvidenceDesign.SYNTHETIC, 0.00),
    )

    def __post_init__(self) -> None:
        supplied = [design for design, _ in self.weights]

        if len(supplied) != len(set(supplied)):
            raise EvidenceContractError(
                "fidelity policy contains duplicate evidence designs"
            )

        if set(supplied) != set(EvidenceDesign):
            raise EvidenceContractError(
                "fidelity policy must define every evidence design"
            )

        for design, weight in self.weights:
            if not 0.0 <= float(weight) <= 1.0:
                raise EvidenceContractError(
                    f"invalid fidelity weight for {design.value}"
                )

    def weight_for(self, design: EvidenceDesign) -> float:
        return dict(self.weights)[design]

    def as_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "weights": {
                design.value: weight
                for design, weight in sorted(
                    self.weights,
                    key=lambda item: item[0].value,
                )
            },
        }

    @property
    def policy_digest(self) -> str:
        return canonical_digest(self.as_dict())


DEFAULT_FIDELITY_POLICY = FidelityPolicy()


@dataclass(frozen=True)
class OutcomeEvidence:
    """Immutable aggregate outcome evidence without direct identifiers."""

    evidence_id: str
    client_scope_id: str
    scenario_digest: str
    cell_id: str
    outcome_name: str
    successes: int
    trials: int
    design: EvidenceDesign
    collected_at: str
    source_digest: str
    stratum: tuple[tuple[str, str], ...] = ()
    randomization_digest: str | None = None
    adjustment_digest: str | None = None

    def __post_init__(self) -> None:
        if not _EVIDENCE_ID_PATTERN.fullmatch(self.evidence_id):
            raise EvidenceContractError(
                "evidence_id must start with ev_ and contain 8-80 safe characters"
            )

        if not _CLIENT_SCOPE_PATTERN.fullmatch(self.client_scope_id):
            raise EvidenceContractError(
                "client_scope_id must be pseudonymous: client:<16-64 lowercase hex>"
            )

        _validate_digest(
            "scenario_digest",
            self.scenario_digest,
            required=True,
        )
        _validate_digest(
            "source_digest",
            self.source_digest,
            required=True,
        )
        _validate_digest(
            "randomization_digest",
            self.randomization_digest,
            required=False,
        )
        _validate_digest(
            "adjustment_digest",
            self.adjustment_digest,
            required=False,
        )
        _validate_timestamp(self.collected_at)

        if not self.cell_id.strip():
            raise EvidenceContractError("cell_id cannot be empty")

        if not self.outcome_name.strip():
            raise EvidenceContractError("outcome_name cannot be empty")

        if self.trials <= 0:
            raise EvidenceContractError("trials must be positive")

        if self.successes < 0 or self.successes > self.trials:
            raise EvidenceContractError(
                "successes must be between zero and trials"
            )

        stratum_keys = [key for key, _ in self.stratum]
        if len(stratum_keys) != len(set(stratum_keys)):
            raise EvidenceContractError(
                "stratum contains duplicate dimensions"
            )

        unknown_strata = set(stratum_keys) - ALLOWED_STRATUM_FIELDS
        if unknown_strata:
            raise EvidenceContractError(
                "unsupported stratum dimensions: "
                + ", ".join(sorted(unknown_strata))
            )

        for key, value in self.stratum:
            if not value.strip() or len(value) > 80:
                raise EvidenceContractError(
                    f"invalid stratum value for {key}"
                )

        if self.design in {
            EvidenceDesign.RANDOMIZED_PILOT,
            EvidenceDesign.SEQUENTIAL_RANDOMIZED,
        } and self.randomization_digest is None:
            raise EvidenceContractError(
                f"{self.design.value} requires randomization_digest"
            )

        if (
            self.design == EvidenceDesign.OBSERVATIONAL_ADJUSTED
            and self.adjustment_digest is None
        ):
            raise EvidenceContractError(
                "observational_adjusted requires adjustment_digest"
            )

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "OutcomeEvidence":
        allowed = {
            "evidence_id",
            "client_scope_id",
            "scenario_digest",
            "cell_id",
            "outcome_name",
            "successes",
            "trials",
            "design",
            "collected_at",
            "source_digest",
            "stratum",
            "randomization_digest",
            "adjustment_digest",
        }
        required = {
            "evidence_id",
            "client_scope_id",
            "scenario_digest",
            "cell_id",
            "outcome_name",
            "successes",
            "trials",
            "design",
            "collected_at",
            "source_digest",
        }

        unknown = set(payload) - allowed
        if unknown:
            raise EvidenceContractError(
                "unknown evidence fields: "
                + ", ".join(sorted(unknown))
            )

        missing = required - set(payload)
        if missing:
            raise EvidenceContractError(
                "missing evidence fields: "
                + ", ".join(sorted(missing))
            )

        raw_stratum = payload.get("stratum", {})
        if not isinstance(raw_stratum, dict):
            raise EvidenceContractError(
                "stratum must be a JSON object"
            )

        try:
            design = EvidenceDesign(str(payload["design"]))
        except ValueError as error:
            raise EvidenceContractError(
                f"unsupported evidence design: {payload['design']}"
            ) from error

        return cls(
            evidence_id=str(payload["evidence_id"]),
            client_scope_id=str(payload["client_scope_id"]),
            scenario_digest=str(payload["scenario_digest"]),
            cell_id=str(payload["cell_id"]),
            outcome_name=str(payload["outcome_name"]),
            successes=int(payload["successes"]),
            trials=int(payload["trials"]),
            design=design,
            collected_at=str(payload["collected_at"]),
            source_digest=str(payload["source_digest"]),
            stratum=tuple(
                sorted(
                    (str(key), str(value))
                    for key, value in raw_stratum.items()
                )
            ),
            randomization_digest=payload.get(
                "randomization_digest"
            ),
            adjustment_digest=payload.get(
                "adjustment_digest"
            ),
        )

    def verdict(self) -> EvidenceVerdict:
        if self.design == EvidenceDesign.SYNTHETIC:
            return EvidenceVerdict.BLOCK_REAL_PRIOR_UPDATE

        if self.design == EvidenceDesign.OBSERVATIONAL_UNADJUSTED:
            return EvidenceVerdict.BLOCK_SHARED_PRIOR_UPDATE

        if self.design == EvidenceDesign.OBSERVATIONAL_ADJUSTED:
            return EvidenceVerdict.REQUIRE_CAUSAL_AND_HUMAN_REVIEW

        return EvidenceVerdict.ELIGIBLE_PENDING_PRIVATEVAULT

    def effective_counts(
        self,
        policy: FidelityPolicy = DEFAULT_FIDELITY_POLICY,
    ) -> dict[str, Any]:
        """Return fractional-likelihood counts.

        These values are mathematical inputs only. Their presence does not
        prove PrivateVault authorization or permit a shared-prior mutation.
        """

        weight = policy.weight_for(self.design)
        failures = self.trials - self.successes

        return {
            "fidelity_weight": weight,
            "effective_successes": self.successes * weight,
            "effective_failures": failures * weight,
            "effective_trials": self.trials * weight,
            "policy_version": policy.version,
            "policy_digest": policy.policy_digest,
            "authorization_granted": False,
        }

    def canonical_payload(self) -> dict[str, Any]:
        return {
            "contract_version": EVIDENCE_CONTRACT_VERSION,
            "evidence_id": self.evidence_id,
            "client_scope_id": self.client_scope_id,
            "scenario_digest": self.scenario_digest,
            "cell_id": self.cell_id,
            "outcome_name": self.outcome_name,
            "successes": self.successes,
            "trials": self.trials,
            "design": self.design.value,
            "collected_at": self.collected_at,
            "source_digest": self.source_digest,
            "stratum": dict(self.stratum),
            "randomization_digest": self.randomization_digest,
            "adjustment_digest": self.adjustment_digest,
            "verdict": self.verdict().value,
        }

    @property
    def evidence_digest(self) -> str:
        return canonical_digest(self.canonical_payload())
