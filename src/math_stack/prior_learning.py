"""Governed multi-client hierarchical prior learning.

This module produces immutable prior-update proposals. It never mutates a
shared prior and never grants itself authorization. The proposal must later be
authorized and consumed through PrivateVault.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict
from dataclasses import dataclass
from statistics import mean
from typing import Any, Iterable

from src.math_stack.observed_evidence import (
    DEFAULT_FIDELITY_POLICY,
    EvidenceVerdict,
    FidelityPolicy,
    OutcomeEvidence,
    canonical_digest,
)


PRIOR_LEARNER_VERSION = "aipersona-multi-client-prior/1.0"

_DIGEST_PATTERN = re.compile(r"^sha256:[a-f0-9]{64}$")
_PRIOR_ID_PATTERN = re.compile(r"^prior_[a-zA-Z0-9_-]{4,80}$")


class PriorLearningError(ValueError):
    """Raised when a prior-learning proposal violates its contract."""


def _validate_digest(name: str, value: str | None) -> None:
    if value is None:
        return

    if not _DIGEST_PATTERN.fullmatch(value):
        raise PriorLearningError(
            f"{name} must be a lowercase sha256:<64 hex> digest"
        )


@dataclass(frozen=True)
class PriorScope:
    """Defines which outcomes may contribute to one shared prior family."""

    prior_key: str
    market: str
    category: str
    outcome_name: str
    scenario_digests: tuple[str, ...]

    def __post_init__(self) -> None:
        for name, value in (
            ("prior_key", self.prior_key),
            ("market", self.market),
            ("category", self.category),
            ("outcome_name", self.outcome_name),
        ):
            if not value.strip():
                raise PriorLearningError(f"{name} cannot be empty")

        if not self.scenario_digests:
            raise PriorLearningError(
                "scope requires at least one eligible scenario digest"
            )

        if len(self.scenario_digests) != len(
            set(self.scenario_digests)
        ):
            raise PriorLearningError(
                "scope contains duplicate scenario digests"
            )

        for digest in self.scenario_digests:
            _validate_digest("scenario_digest", digest)

    def canonical_payload(self) -> dict[str, Any]:
        return {
            "prior_key": self.prior_key,
            "market": self.market,
            "category": self.category,
            "outcome_name": self.outcome_name,
            "scenario_digests": sorted(self.scenario_digests),
        }

    @property
    def scope_digest(self) -> str:
        return canonical_digest(self.canonical_payload())


@dataclass(frozen=True)
class PriorState:
    """Versioned beta hyperprior for a governed outcome family."""

    prior_id: str
    version: int
    scope: PriorScope
    alpha: float
    beta: float
    previous_state_digest: str | None = None

    def __post_init__(self) -> None:
        if not _PRIOR_ID_PATTERN.fullmatch(self.prior_id):
            raise PriorLearningError(
                "prior_id must start with prior_"
            )

        if self.version < 0:
            raise PriorLearningError(
                "prior version cannot be negative"
            )

        if self.alpha <= 0 or self.beta <= 0:
            raise PriorLearningError(
                "alpha and beta must both be positive"
            )

        _validate_digest(
            "previous_state_digest",
            self.previous_state_digest,
        )

    @property
    def prior_mean(self) -> float:
        return self.alpha / (self.alpha + self.beta)

    @property
    def concentration(self) -> float:
        return self.alpha + self.beta

    def canonical_payload(self) -> dict[str, Any]:
        return {
            "prior_id": self.prior_id,
            "version": self.version,
            "scope": self.scope.canonical_payload(),
            "scope_digest": self.scope.scope_digest,
            "alpha": round(self.alpha, 10),
            "beta": round(self.beta, 10),
            "previous_state_digest": self.previous_state_digest,
        }

    @property
    def state_digest(self) -> str:
        return canonical_digest(self.canonical_payload())


class MultiClientPriorLearner:
    """Estimate a beta hyperprior across pseudonymous client units.

    Each client is treated as one higher-level observational unit. Evidence
    fidelity changes that client's effective sample size. Per-client capping
    prevents one large client from silently dominating the shared prior.
    """

    def __init__(
        self,
        *,
        minimum_clients: int = 3,
        max_effective_trials_per_client: float = 2_000.0,
        minimum_concentration: float = 2.0,
        maximum_concentration: float = 500.0,
    ):
        if minimum_clients < 3:
            raise PriorLearningError(
                "minimum_clients must be at least three"
            )

        if max_effective_trials_per_client <= 0:
            raise PriorLearningError(
                "max effective trials must be positive"
            )

        if minimum_concentration <= 0:
            raise PriorLearningError(
                "minimum concentration must be positive"
            )

        if maximum_concentration <= minimum_concentration:
            raise PriorLearningError(
                "maximum concentration must exceed minimum"
            )

        self.minimum_clients = minimum_clients
        self.max_effective_trials_per_client = (
            float(max_effective_trials_per_client)
        )
        self.minimum_concentration = float(
            minimum_concentration
        )
        self.maximum_concentration = float(
            maximum_concentration
        )

    def propose(
        self,
        prior: PriorState,
        evidence_records: Iterable[OutcomeEvidence],
        *,
        policy: FidelityPolicy = DEFAULT_FIDELITY_POLICY,
    ) -> dict[str, Any]:
        records = list(evidence_records)
        self._validate_unique_evidence(records)

        included: list[OutcomeEvidence] = []
        excluded: list[dict[str, Any]] = []

        for evidence in records:
            self._validate_scope(prior.scope, evidence)
            verdict = evidence.verdict()

            if verdict == EvidenceVerdict.ELIGIBLE_PENDING_PRIVATEVAULT:
                included.append(evidence)
            else:
                excluded.append(
                    {
                        "evidence_id": evidence.evidence_id,
                        "evidence_digest": evidence.evidence_digest,
                        "design": evidence.design.value,
                        "verdict": verdict.value,
                        "reason": self._exclusion_reason(verdict),
                    }
                )

        clients = self._aggregate_clients(
            included,
            policy=policy,
        )
        client_count = len(clients)

        base_payload: dict[str, Any] = {
            "proposal_spec": PRIOR_LEARNER_VERSION,
            "prior_id": prior.prior_id,
            "from_version": prior.version,
            "from_state_digest": prior.state_digest,
            "scope_digest": prior.scope.scope_digest,
            "fidelity_policy_digest": policy.policy_digest,
            "minimum_clients": self.minimum_clients,
            "included_evidence_digests": sorted(
                evidence.evidence_digest
                for evidence in included
            ),
            "excluded_evidence": sorted(
                excluded,
                key=lambda row: row["evidence_id"],
            ),
            "client_summaries": clients,
            "client_count": client_count,
            "secure_aggregation_status": "NOT_CONFIGURED",
            "differential_privacy_status": (
                "REQUIRED_BEFORE_CROSS_CLIENT_EXTERNAL_RELEASE"
            ),
            "mutation_applied": False,
            "authorization_status": "NOT_REQUESTED",
        }

        if client_count < self.minimum_clients:
            return self._finalize_proposal(
                {
                    **base_payload,
                    "status": "INSUFFICIENT_CLIENT_DIVERSITY",
                    "proposed_state": None,
                    "estimation": None,
                    "blocked_reason": (
                        f"requires at least {self.minimum_clients} "
                        f"eligible pseudonymous clients; received "
                        f"{client_count}"
                    ),
                }
            )

        estimation = self._estimate_hyperprior(
            prior,
            clients,
        )
        proposed_state = PriorState(
            prior_id=prior.prior_id,
            version=prior.version + 1,
            scope=prior.scope,
            alpha=estimation["proposed_alpha"],
            beta=estimation["proposed_beta"],
            previous_state_digest=prior.state_digest,
        )

        return self._finalize_proposal(
            {
                **base_payload,
                "status": "READY_FOR_PRIVATEVAULT_REVIEW",
                "estimation": estimation,
                "proposed_state": {
                    **proposed_state.canonical_payload(),
                    "state_digest": proposed_state.state_digest,
                },
                "blocked_reason": None,
            }
        )

    def _aggregate_clients(
        self,
        records: list[OutcomeEvidence],
        *,
        policy: FidelityPolicy,
    ) -> list[dict[str, Any]]:
        grouped: dict[str, list[OutcomeEvidence]] = defaultdict(list)

        for evidence in records:
            grouped[evidence.client_scope_id].append(evidence)

        summaries: list[dict[str, Any]] = []

        for client_scope_id in sorted(grouped):
            client_records = grouped[client_scope_id]
            effective_successes = 0.0
            effective_failures = 0.0
            designs: set[str] = set()
            evidence_digests: list[str] = []

            for evidence in client_records:
                effective = evidence.effective_counts(policy)
                effective_successes += float(
                    effective["effective_successes"]
                )
                effective_failures += float(
                    effective["effective_failures"]
                )
                designs.add(evidence.design.value)
                evidence_digests.append(
                    evidence.evidence_digest
                )

            effective_trials = (
                effective_successes + effective_failures
            )
            cap_applied = (
                effective_trials
                > self.max_effective_trials_per_client
            )

            if cap_applied:
                scale = (
                    self.max_effective_trials_per_client
                    / effective_trials
                )
                effective_successes *= scale
                effective_failures *= scale
                effective_trials = (
                    self.max_effective_trials_per_client
                )

            # Jeffreys smoothing keeps rates away from exact 0 and 1.
            smoothed_rate = (
                effective_successes + 0.5
            ) / (effective_trials + 1.0)

            summaries.append(
                {
                    "client_scope_id": client_scope_id,
                    "evidence_count": len(client_records),
                    "evidence_digests": sorted(
                        evidence_digests
                    ),
                    "designs": sorted(designs),
                    "effective_successes": round(
                        effective_successes,
                        8,
                    ),
                    "effective_failures": round(
                        effective_failures,
                        8,
                    ),
                    "effective_trials": round(
                        effective_trials,
                        8,
                    ),
                    "smoothed_rate": round(
                        smoothed_rate,
                        10,
                    ),
                    "client_cap_applied": cap_applied,
                }
            )

        return summaries

    def _estimate_hyperprior(
        self,
        prior: PriorState,
        clients: list[dict[str, Any]],
    ) -> dict[str, Any]:
        rates = [
            float(client["smoothed_rate"])
            for client in clients
        ]
        empirical_mean = mean(rates)

        observed_variance = sum(
            (rate - empirical_mean) ** 2
            for rate in rates
        ) / (len(rates) - 1)

        within_client_variances = [
            (
                rate
                * (1.0 - rate)
                / (float(client["effective_trials"]) + 1.0)
            )
            for rate, client in zip(rates, clients)
        ]
        average_within_variance = mean(
            within_client_variances
        )

        between_client_variance = max(
            observed_variance - average_within_variance,
            1e-8,
        )

        raw_concentration = (
            empirical_mean
            * (1.0 - empirical_mean)
            / between_client_variance
            - 1.0
        )
        empirical_concentration = min(
            self.maximum_concentration,
            max(
                self.minimum_concentration,
                raw_concentration,
            ),
        )

        # Regularize the new empirical estimate toward the prior.
        blend_weight = min(
            0.90,
            len(clients) / (len(clients) + 5.0),
        )
        proposed_mean = (
            (1.0 - blend_weight) * prior.prior_mean
            + blend_weight * empirical_mean
        )

        # Geometric blending is appropriate for positive concentration.
        proposed_concentration = math.exp(
            (1.0 - blend_weight)
            * math.log(prior.concentration)
            + blend_weight
            * math.log(empirical_concentration)
        )
        proposed_concentration = min(
            self.maximum_concentration,
            max(
                self.minimum_concentration,
                proposed_concentration,
            ),
        )

        proposed_alpha = (
            proposed_mean * proposed_concentration
        )
        proposed_beta = (
            (1.0 - proposed_mean)
            * proposed_concentration
        )

        return {
            "method": (
                "weighted_beta_binomial_empirical_bayes_moments"
            ),
            "client_unit_weighting": "one_client_one_rate",
            "fidelity_effect": (
                "fractional_likelihood_effective_sample_size"
            ),
            "prior_mean": round(prior.prior_mean, 10),
            "prior_concentration": round(
                prior.concentration,
                10,
            ),
            "empirical_client_mean": round(
                empirical_mean,
                10,
            ),
            "observed_client_variance": round(
                observed_variance,
                12,
            ),
            "average_within_client_variance": round(
                average_within_variance,
                12,
            ),
            "estimated_between_client_variance": round(
                between_client_variance,
                12,
            ),
            "empirical_concentration": round(
                empirical_concentration,
                10,
            ),
            "blend_weight": round(blend_weight, 10),
            "proposed_mean": round(
                proposed_mean,
                10,
            ),
            "proposed_concentration": round(
                proposed_concentration,
                10,
            ),
            "proposed_alpha": round(
                proposed_alpha,
                10,
            ),
            "proposed_beta": round(
                proposed_beta,
                10,
            ),
            "claim_boundary": (
                "This estimates a governed cross-client hyperprior; "
                "it is not a client-specific conversion forecast."
            ),
        }

    @staticmethod
    def _validate_scope(
        scope: PriorScope,
        evidence: OutcomeEvidence,
    ) -> None:
        if evidence.outcome_name != scope.outcome_name:
            raise PriorLearningError(
                f"evidence {evidence.evidence_id} outcome "
                f"{evidence.outcome_name} does not match "
                f"scope outcome {scope.outcome_name}"
            )

        if (
            evidence.scenario_digest
            not in set(scope.scenario_digests)
        ):
            raise PriorLearningError(
                f"evidence {evidence.evidence_id} scenario "
                "is outside the governed prior scope"
            )

    @staticmethod
    def _validate_unique_evidence(
        records: list[OutcomeEvidence],
    ) -> None:
        ids = [
            evidence.evidence_id
            for evidence in records
        ]
        digests = [
            evidence.evidence_digest
            for evidence in records
        ]

        if len(ids) != len(set(ids)):
            raise PriorLearningError(
                "duplicate evidence_id detected"
            )

        if len(digests) != len(set(digests)):
            raise PriorLearningError(
                "duplicate evidence digest detected"
            )

    @staticmethod
    def _exclusion_reason(
        verdict: EvidenceVerdict,
    ) -> str:
        return {
            EvidenceVerdict.REQUIRE_CAUSAL_AND_HUMAN_REVIEW: (
                "adjusted observational evidence requires "
                "separate causal and human approval"
            ),
            EvidenceVerdict.BLOCK_SHARED_PRIOR_UPDATE: (
                "unadjusted observational evidence cannot "
                "update a shared prior"
            ),
            EvidenceVerdict.BLOCK_REAL_PRIOR_UPDATE: (
                "synthetic evidence cannot update a real-outcome prior"
            ),
        }[verdict]

    @staticmethod
    def _finalize_proposal(
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        proposal_digest = canonical_digest(payload)

        action_intent = {
            "action_type": "AI_PERSONA_SHARED_PRIOR_UPDATE",
            "consequential": True,
            "prior_id": payload["prior_id"],
            "from_version": payload["from_version"],
            "from_state_digest": payload[
                "from_state_digest"
            ],
            "proposed_state_digest": (
                payload["proposed_state"]["state_digest"]
                if payload["proposed_state"]
                else None
            ),
            "proposal_digest": proposal_digest,
            "evidence_digests": payload[
                "included_evidence_digests"
            ],
            "fidelity_policy_digest": payload[
                "fidelity_policy_digest"
            ],
            "provider": None,
            "endpoint": None,
            "credential": None,
            "execution_authority": "NONE",
        }

        return {
            **payload,
            "proposal_digest": proposal_digest,
            "privatevault_action_intent": action_intent,
        }
