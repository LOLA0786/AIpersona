"""Kokos Desserts D2C governed causal scenario.

Public brand context is real. All response rows are synthetic and must
not be presented as Kokos customer evidence or conversion forecasts.
"""

from __future__ import annotations

import base64
import random
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT))

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
)

from src.math_stack.causal_graph_authorization import (
    GRAPH_PERMIT_SPEC,
    GRAPH_TRUST_SPEC,
    REGISTER_ACTION,
)
from src.math_stack.causal_graph_registry import (
    SQLiteCausalGraphRegistry,
)
from src.math_stack.causal_sensitivity import (
    CausalQuestion,
    CausalSensitivityEngine,
    EdgeChange,
    EdgeOperation,
    propose_graph_alternative,
)
from src.math_stack.constrained_causal_discovery import (
    ConstrainedDiscoveryEngine,
    DiscoveryConstraints,
    EvidenceSource,
)
from src.math_stack.prior_authorization import (
    canonical_bytes,
    canonical_digest,
)


def b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(
        value
    ).rstrip(b"=").decode("ascii")


def kokos_synthetic_rows() -> list[dict[str, float]]:
    """Synthetic creative-response scenario, not Kokos outcomes."""

    generator = random.Random(24082026)
    rows = []

    for _ in range(500):
        premium_message = float(
            generator.randrange(2)
        )
        price_sensitivity = generator.random()

        quality_trust = (
            0.70 * premium_message
            - 0.22 * price_sensitivity
            + generator.gauss(0.0, 0.13)
        )
        indulgence_relevance = (
            0.55 * premium_message
            - 0.10 * price_sensitivity
            + generator.gauss(0.0, 0.15)
        )
        family_sharing_fit = (
            0.30 * quality_trust
            + 0.38 * indulgence_relevance
            + generator.gauss(0.0, 0.14)
        )
        purchase_intent = (
            0.32 * quality_trust
            + 0.27 * indulgence_relevance
            + 0.20 * family_sharing_fit
            - 0.45 * price_sensitivity
            + generator.gauss(0.0, 0.16)
        )

        rows.append(
            {
                "family_sharing_fit": family_sharing_fit,
                "indulgence_relevance": indulgence_relevance,
                "premium_message": premium_message,
                "price_sensitivity": price_sensitivity,
                "purchase_intent": purchase_intent,
                "quality_trust": quality_trust,
            }
        )

    return rows


constraints = DiscoveryConstraints(
    temporal_tiers=(
        (
            "premium_message",
            "price_sensitivity",
        ),
        (
            "indulgence_relevance",
            "quality_trust",
        ),
        ("family_sharing_fit",),
        ("purchase_intent",),
    ),
    required_edges=(
        (
            "price_sensitivity",
            "purchase_intent",
        ),
        (
            "quality_trust",
            "purchase_intent",
        ),
    ),
    forbidden_edges=(
        (
            "premium_message",
            "purchase_intent",
        ),
    ),
    maximum_parents=4,
    minimum_bic_improvement=2.0,
    bootstrap_rounds=32,
    stability_threshold=0.75,
)

proposal = ConstrainedDiscoveryEngine().propose(
    rows=kokos_synthetic_rows(),
    constraints=constraints,
    graph_id="cgraph_kokos_premium_message_0001",
    evidence_source=EvidenceSource.SYNTHETIC,
    bootstrap_seed=83017,
)

selected_edges = [
    evidence
    for evidence in proposal.edge_evidence
    if evidence.selected
]

selected_pairs = {
    (
        evidence.parent,
        evidence.child,
    )
    for evidence in selected_edges
}

required_sensitivity_edge = (
    "premium_message",
    "quality_trust",
)

if required_sensitivity_edge not in selected_pairs:
    raise RuntimeError(
        "Expected premium_message -> quality_trust "
        "was not stable enough for this scenario."
    )

alternative = propose_graph_alternative(
    base_graph=proposal.candidate_graph,
    graph_id="cgraph_kokos_without_quality_path_0002",
    changes=(
        EdgeChange(
            parent="premium_message",
            child="quality_trust",
            operation=EdgeOperation.REMOVE,
        ),
    ),
    assumption_note=(
        "Sensitivity case where premium messaging "
        "does not increase perceived quality trust."
    ),
)

sensitivity = CausalSensitivityEngine().analyze(
    question=CausalQuestion(
        question_id="cq_kokos_premium_to_purchase_0001",
        treatment="premium_message",
        outcome="purchase_intent",
        low_value=0.0,
        high_value=1.0,
    ),
    graphs=(
        proposal.candidate_graph,
        alternative,
    ),
)

private_key = Ed25519PrivateKey.generate()
public_key = private_key.public_key().public_bytes(
    encoding=serialization.Encoding.Raw,
    format=serialization.PublicFormat.Raw,
)

key_id = "key_kokos_review_01"
trust_bundle = {
    "trust_spec": GRAPH_TRUST_SPEC,
    "bundle_id": "trust_kokos_review_0001",
    "keys": [
        {
            "key_id": key_id,
            "algorithm": "ED25519",
            "public_key_b64url": b64url(public_key),
            "status": "ACTIVE",
            "allowed_actions": [
                REGISTER_ACTION,
            ],
        }
    ],
}

operation_time = datetime(
    2026,
    8,
    3,
    11,
    0,
    tzinfo=timezone.utc,
)

graph = proposal.candidate_graph
permit_payload = {
    "permit_spec": GRAPH_PERMIT_SPEC,
    "permit_id": "permit_kokos_graph_review_0001",
    "decision": "ALLOW",
    "action": REGISTER_ACTION,
    "proposal_digest": proposal.proposal_digest,
    "candidate_graph_digest": graph.graph_digest,
    "graph_id": graph.graph_id,
    "graph_version": graph.version,
    "dataset_digest": proposal.dataset_digest,
    "constraints_digest": proposal.constraints_digest,
    "evidence_source": proposal.evidence_source.value,
    "policy_digest": canonical_digest(
        {
            "brand": "Kokos Desserts",
            "allowed_use": "sensitivity-review-only",
            "version": 1,
        }
    ),
    "trust_bundle_digest": canonical_digest(
        trust_bundle
    ),
    "signing_key_id": key_id,
    "issued_at": (
        operation_time
        - timedelta(minutes=1)
    ).isoformat(),
    "expires_at": (
        operation_time
        + timedelta(minutes=5)
    ).isoformat(),
}

envelope = {
    "payload": permit_payload,
    "signature_b64url": b64url(
        private_key.sign(
            canonical_bytes(permit_payload)
        )
    ),
}

with tempfile.TemporaryDirectory() as directory:
    registry = SQLiteCausalGraphRegistry(
        Path(directory) / "kokos_registry.sqlite3"
    )

    registered = registry.register_authorized_graph(
        envelope=envelope,
        proposal=proposal,
        trust_bundle=trust_bundle,
        now=operation_time,
    )

    verified_chain = (
        registry.verify_registration_chain(
            proposals_by_digest={
                proposal.proposal_digest: proposal,
            },
            trust_bundles_by_digest={
                canonical_digest(
                    trust_bundle
                ): trust_bundle,
            },
        )
    )

payload = proposal.to_payload()
effect_interval = sensitivity[
    "per_unit_effect_interval"
]

print("=" * 76)
print("KOKOS DESSERTS — D2C PREMIUM-MESSAGING SCENARIO")
print("=" * 76)
print()
print("BUSINESS QUESTION")
print(
    "  Does premium-quality messaging improve purchase intent "
    "for Kokos chocolate puddings?"
)
print()
print("EVIDENCE BOUNDARY")
print("  Brand context                 : PUBLIC BRAND INFORMATION")
print("  Response evidence             : SYNTHETIC SCENARIO ONLY")
print("  Synthetic rows                :", proposal.sample_count)
print("  Raw rows retained             :", payload["raw_rows_retained"])
print("  Real Kokos conversions used   : NO")
print()
print("STABLE ASSOCIATIONS PROPOSED")
for edge in selected_edges:
    coefficient = (
        "required"
        if edge.coefficient is None
        else f"{edge.coefficient:+.3f}"
    )
    print(
        f"  {edge.parent:22s} -> {edge.child:22s} "
        f"stability={edge.selection_frequency:.2f} "
        f"coefficient={coefficient}"
    )
print()
print("CAUSAL SENSITIVITY")
print("  Alternative graphs            :", sensitivity["graph_count"])
print("  Robustness                    :", sensitivity["robustness"])
print(
    "  Synthetic effect interval     : "
    f"[{effect_interval['minimum']:+.3f}, "
    f"{effect_interval['maximum']:+.3f}]"
)
print("  Causal claim allowed          :", sensitivity["causal_claim_allowed"])
print(
    "  Commercial forecast status   :",
    sensitivity["commercial_forecast_status"],
)
print()
print("GOVERNED REGISTRATION")
print(
    "  Permit verification          :",
    registered[
        "verification_receipt"
    ]["verification_status"],
)
print(
    "  Permit scope                 :",
    registered[
        "verification_receipt"
    ]["registration_scope"],
)
print(
    "  Permit consumed atomically   :",
    registered["closure"]["single_use_consumed"],
)
print(
    "  Registry mutation applied    :",
    registered["closure"]["mutation_applied"],
)
print(
    "  Causal claim authorized      :",
    registered["closure"]["causal_claim_authorized"],
)
print(
    "  Commercial forecast allowed :",
    registered[
        "closure"
    ]["commercial_forecast_authorized"],
)
print("  Evidence chain               :", verified_chain["status"])
print(
    "  Signatures reverified        :",
    verified_chain[
        "cryptographic_permits_reverified"
    ],
)
print()
print("HONEST RECOMMENDATION")
print(
    "  Use this result only to choose the next randomized Kokos "
    "creative pilot."
)
print(
    "  Do not promise sales lift until real held-out Kokos "
    "conversion evidence is ingested."
)
print("=" * 76)
