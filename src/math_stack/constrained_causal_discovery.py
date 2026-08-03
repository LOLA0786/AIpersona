"""Constrained data-driven causal graph proposals.

The algorithm uses:

* deployment-owned temporal tiers to orient possible edges;
* required and forbidden domain constraints;
* greedy Gaussian BIC forward selection;
* deterministic bootstrap stability selection;
* governed, digest-bound proposal artifacts.

Selected edges remain predictive associations constrained by domain
ordering. They are not automatically identified causal relationships.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .causal_sensitivity import (
    CausalGraph,
    CausalSpecificationError,
    GraphOrigin,
    StructuralEquation,
)
from .observed_evidence import canonical_digest


DISCOVERY_CONSTRAINT_SPEC = (
    "aipersona-causal-discovery-constraints/1.0"
)
DISCOVERY_PROPOSAL_SPEC = (
    "aipersona-causal-discovery-proposal/1.0"
)


class EvidenceSource(str, Enum):
    SYNTHETIC = "SYNTHETIC"
    OBSERVED_UNADJUSTED = "OBSERVED_UNADJUSTED"
    OBSERVED_ADJUSTED = "OBSERVED_ADJUSTED"
    RANDOMIZED_PILOT = "RANDOMIZED_PILOT"


def _finite(
    field_name: str,
    value: Any,
) -> float:
    if isinstance(value, bool):
        raise CausalSpecificationError(
            f"{field_name} must be numeric"
        )

    try:
        result = float(value)
    except (TypeError, ValueError) as error:
        raise CausalSpecificationError(
            f"{field_name} must be numeric"
        ) from error

    if not math.isfinite(result):
        raise CausalSpecificationError(
            f"{field_name} must be finite"
        )

    return result


def _validate_edge_tuple(
    field_name: str,
    edges: tuple[tuple[str, str], ...],
) -> None:
    if not isinstance(edges, tuple):
        raise CausalSpecificationError(
            f"{field_name} must be an immutable tuple"
        )

    for edge in edges:
        if (
            not isinstance(edge, tuple)
            or len(edge) != 2
            or not all(
                isinstance(node, str)
                for node in edge
            )
        ):
            raise CausalSpecificationError(
                f"{field_name} contains an invalid edge"
            )

        if edge[0] == edge[1]:
            raise CausalSpecificationError(
                "self-causal constraints are forbidden"
            )

    if (
        len(set(edges)) != len(edges)
        or list(edges) != sorted(edges)
    ):
        raise CausalSpecificationError(
            f"{field_name} must be unique and sorted"
        )


@dataclass(frozen=True)
class DiscoveryConstraints:
    temporal_tiers: tuple[
        tuple[str, ...],
        ...,
    ]
    required_edges: tuple[
        tuple[str, str],
        ...,
    ] = ()
    forbidden_edges: tuple[
        tuple[str, str],
        ...,
    ] = ()
    maximum_parents: int = 3
    minimum_bic_improvement: float = 2.0
    bootstrap_rounds: int = 24
    stability_threshold: float = 0.75
    ridge: float = 1e-8

    def __post_init__(self) -> None:
        if (
            not isinstance(
                self.temporal_tiers,
                tuple,
            )
            or len(self.temporal_tiers) < 2
        ):
            raise CausalSpecificationError(
                "at least two temporal tiers are required"
            )

        all_nodes: list[str] = []

        for tier in self.temporal_tiers:
            if (
                not isinstance(tier, tuple)
                or not tier
                or list(tier) != sorted(tier)
                or len(set(tier)) != len(tier)
            ):
                raise CausalSpecificationError(
                    "each temporal tier must be "
                    "non-empty, unique, and sorted"
                )

            for node in tier:
                if (
                    not isinstance(node, str)
                    or not node
                ):
                    raise CausalSpecificationError(
                        "temporal tier node is invalid"
                    )
                all_nodes.append(node)

        if len(set(all_nodes)) != len(all_nodes):
            raise CausalSpecificationError(
                "a node may occur in only one temporal tier"
            )

        _validate_edge_tuple(
            "required_edges",
            self.required_edges,
        )
        _validate_edge_tuple(
            "forbidden_edges",
            self.forbidden_edges,
        )

        required = set(self.required_edges)
        forbidden = set(self.forbidden_edges)

        if required & forbidden:
            raise CausalSpecificationError(
                "an edge cannot be both required and forbidden"
            )

        node_set = set(all_nodes)
        tiers = self.tier_by_node

        for parent, child in (
            *self.required_edges,
            *self.forbidden_edges,
        ):
            if (
                parent not in node_set
                or child not in node_set
            ):
                raise CausalSpecificationError(
                    "edge constraint references unknown node"
                )

        for parent, child in self.required_edges:
            if tiers[parent] >= tiers[child]:
                raise CausalSpecificationError(
                    "required edge violates temporal ordering"
                )

        if (
            not isinstance(self.maximum_parents, int)
            or isinstance(
                self.maximum_parents,
                bool,
            )
            or not 1 <= self.maximum_parents <= 12
        ):
            raise CausalSpecificationError(
                "maximum_parents must be between 1 and 12"
            )

        for child in all_nodes:
            required_count = sum(
                edge_child == child
                for _, edge_child
                in self.required_edges
            )
            if required_count > self.maximum_parents:
                raise CausalSpecificationError(
                    "required parents exceed maximum_parents"
                )

        bic_improvement = _finite(
            "minimum_bic_improvement",
            self.minimum_bic_improvement,
        )
        if bic_improvement <= 0:
            raise CausalSpecificationError(
                "minimum_bic_improvement must be positive"
            )

        if (
            not isinstance(
                self.bootstrap_rounds,
                int,
            )
            or isinstance(
                self.bootstrap_rounds,
                bool,
            )
            or not 10
            <= self.bootstrap_rounds
            <= 500
        ):
            raise CausalSpecificationError(
                "bootstrap_rounds must be between 10 and 500"
            )

        threshold = _finite(
            "stability_threshold",
            self.stability_threshold,
        )
        if not 0.5 <= threshold <= 1.0:
            raise CausalSpecificationError(
                "stability_threshold must be between 0.5 and 1"
            )

        ridge = _finite(
            "ridge",
            self.ridge,
        )
        if not 0 < ridge <= 1.0:
            raise CausalSpecificationError(
                "ridge must be in (0, 1]"
            )

    @property
    def nodes(self) -> tuple[str, ...]:
        return tuple(
            sorted(
                node
                for tier in self.temporal_tiers
                for node in tier
            )
        )

    @property
    def tier_by_node(self) -> dict[str, int]:
        return {
            node: tier_index
            for tier_index, tier
            in enumerate(self.temporal_tiers)
            for node in tier
        }

    @property
    def allowed_edges(
        self,
    ) -> tuple[tuple[str, str], ...]:
        tiers = self.tier_by_node
        forbidden = set(
            self.forbidden_edges
        )

        return tuple(
            sorted(
                (parent, child)
                for parent in self.nodes
                for child in self.nodes
                if (
                    tiers[parent] < tiers[child]
                    and (
                        parent,
                        child,
                    ) not in forbidden
                )
            )
        )

    def to_payload(self) -> dict[str, Any]:
        return {
            "constraint_spec": (
                DISCOVERY_CONSTRAINT_SPEC
            ),
            "temporal_tiers": [
                list(tier)
                for tier in self.temporal_tiers
            ],
            "required_edges": [
                {
                    "parent": parent,
                    "child": child,
                }
                for parent, child
                in self.required_edges
            ],
            "forbidden_edges": [
                {
                    "parent": parent,
                    "child": child,
                }
                for parent, child
                in self.forbidden_edges
            ],
            "maximum_parents": (
                self.maximum_parents
            ),
            "minimum_bic_improvement": float(
                self.minimum_bic_improvement
            ),
            "bootstrap_rounds": (
                self.bootstrap_rounds
            ),
            "stability_threshold": float(
                self.stability_threshold
            ),
            "ridge": float(self.ridge),
            "orientation_authority": (
                "DEPLOYMENT_OWNED_TEMPORAL_TIERS"
            ),
            "model_may_change_constraints": False,
        }

    @property
    def constraints_digest(self) -> str:
        return canonical_digest(
            self.to_payload()
        )


@dataclass(frozen=True)
class EdgeEvidence:
    parent: str
    child: str
    selected: bool
    selection_frequency: float
    selection_basis: str
    coefficient: float | None
    full_data_bic_improvement: float | None

    def to_payload(self) -> dict[str, Any]:
        return {
            "parent": self.parent,
            "child": self.child,
            "selected": self.selected,
            "selection_frequency": (
                self.selection_frequency
            ),
            "selection_basis": (
                self.selection_basis
            ),
            "coefficient": self.coefficient,
            "full_data_bic_improvement": (
                self.full_data_bic_improvement
            ),
        }


@dataclass(frozen=True)
class DiscoveryProposal:
    candidate_graph: CausalGraph
    dataset_digest: str
    constraints_digest: str
    evidence_source: EvidenceSource
    sample_count: int
    bootstrap_seed: int
    bootstrap_rounds: int
    edge_evidence: tuple[
        EdgeEvidence,
        ...,
    ]

    def to_payload(self) -> dict[str, Any]:
        return {
            "proposal_spec": (
                DISCOVERY_PROPOSAL_SPEC
            ),
            "candidate_graph": (
                self.candidate_graph.to_payload()
            ),
            "candidate_graph_digest": (
                self.candidate_graph.graph_digest
            ),
            "dataset_digest": (
                self.dataset_digest
            ),
            "constraints_digest": (
                self.constraints_digest
            ),
            "evidence_source": (
                self.evidence_source.value
            ),
            "sample_count": self.sample_count,
            "bootstrap_seed": (
                self.bootstrap_seed
            ),
            "bootstrap_rounds": (
                self.bootstrap_rounds
            ),
            "edge_evidence": [
                evidence.to_payload()
                for evidence in self.edge_evidence
            ],
            "algorithm": (
                "TEMPORAL_TIER_CONSTRAINED_GREEDY_"
                "GAUSSIAN_BIC_WITH_BOOTSTRAP_STABILITY"
            ),
            "edge_interpretation": (
                "PREDICTIVE_ASSOCIATION_CONSTRAINED_"
                "BY_DOMAIN_ORDER"
            ),
            "identification_status": (
                "NOT_IDENTIFIED_AS_CAUSAL"
            ),
            "causal_claim_allowed": False,
            "commercial_forecast_status": (
                "BLOCKED_PENDING_REAL_IDENTIFICATION"
            ),
            "proposal_only": True,
            "mutation_applied": False,
            "model_proposals_have_authority": False,
            "privatevault_authorization_status": (
                "NOT_EVALUATED"
            ),
            "human_review_required": True,
            "raw_rows_retained": False,
            "dataset_digest_is_anonymization": False,
        }

    @property
    def proposal_digest(self) -> str:
        return canonical_digest(
            self.to_payload()
        )


@dataclass(frozen=True)
class _LinearFit:
    intercept: float
    weights: tuple[
        tuple[str, float],
        ...,
    ]
    bic: float


def _solve_linear_system(
    matrix: list[list[float]],
    target: list[float],
) -> list[float]:
    size = len(target)
    augmented = [
        list(matrix[row]) + [target[row]]
        for row in range(size)
    ]

    for column in range(size):
        pivot = max(
            range(column, size),
            key=lambda row: abs(
                augmented[row][column]
            ),
        )

        if abs(
            augmented[pivot][column]
        ) < 1e-14:
            raise CausalSpecificationError(
                "regression design is numerically singular"
            )

        augmented[column], augmented[pivot] = (
            augmented[pivot],
            augmented[column],
        )

        divisor = augmented[column][column]
        augmented[column] = [
            value / divisor
            for value in augmented[column]
        ]

        for row in range(size):
            if row == column:
                continue

            factor = augmented[row][column]
            if factor == 0:
                continue

            augmented[row] = [
                current - factor * pivot_value
                for current, pivot_value
                in zip(
                    augmented[row],
                    augmented[column],
                )
            ]

    return [
        augmented[row][-1]
        for row in range(size)
    ]


def _fit_linear_model(
    rows: list[dict[str, float]],
    child: str,
    parents: tuple[str, ...],
    ridge: float,
) -> _LinearFit:
    columns = 1 + len(parents)
    xtx = [
        [0.0] * columns
        for _ in range(columns)
    ]
    xty = [0.0] * columns

    for row in rows:
        design = [
            1.0,
            *(
                row[parent]
                for parent in parents
            ),
        ]
        target = row[child]

        for left in range(columns):
            xty[left] += (
                design[left] * target
            )
            for right in range(columns):
                xtx[left][right] += (
                    design[left]
                    * design[right]
                )

    for index in range(1, columns):
        xtx[index][index] += ridge

    coefficients = _solve_linear_system(
        xtx,
        xty,
    )

    residual_sum_squares = 0.0
    for row in rows:
        predicted = coefficients[0]
        for index, parent in enumerate(
            parents,
            start=1,
        ):
            predicted += (
                coefficients[index]
                * row[parent]
            )

        residual = row[child] - predicted
        residual_sum_squares += (
            residual * residual
        )

    sample_count = len(rows)
    variance = max(
        residual_sum_squares / sample_count,
        1e-15,
    )

    # Includes intercept and residual-variance parameter.
    parameter_count = len(parents) + 2
    bic = (
        sample_count * math.log(variance)
        + parameter_count
        * math.log(sample_count)
    )

    return _LinearFit(
        intercept=coefficients[0],
        weights=tuple(
            (
                parent,
                coefficients[index],
            )
            for index, parent in enumerate(
                parents,
                start=1,
            )
        ),
        bic=bic,
    )


def _select_parents(
    *,
    rows: list[dict[str, float]],
    child: str,
    constraints: DiscoveryConstraints,
) -> tuple[str, ...]:
    required = sorted(
        parent
        for parent, edge_child
        in constraints.required_edges
        if edge_child == child
    )
    allowed = sorted(
        parent
        for parent, edge_child
        in constraints.allowed_edges
        if edge_child == child
    )

    selected = list(required)
    current_fit = _fit_linear_model(
        rows,
        child,
        tuple(sorted(selected)),
        float(constraints.ridge),
    )

    while (
        len(selected)
        < constraints.maximum_parents
    ):
        best_parent = None
        best_fit = None
        best_improvement = float("-inf")

        for parent in allowed:
            if parent in selected:
                continue

            trial_parents = tuple(
                sorted(
                    (*selected, parent)
                )
            )
            trial_fit = _fit_linear_model(
                rows,
                child,
                trial_parents,
                float(constraints.ridge),
            )
            improvement = (
                current_fit.bic
                - trial_fit.bic
            )

            if (
                improvement
                > best_improvement + 1e-12
                or (
                    abs(
                        improvement
                        - best_improvement
                    )
                    <= 1e-12
                    and (
                        best_parent is None
                        or parent < best_parent
                    )
                )
            ):
                best_parent = parent
                best_fit = trial_fit
                best_improvement = improvement

        if (
            best_parent is None
            or best_fit is None
            or best_improvement
            < constraints.minimum_bic_improvement
        ):
            break

        selected.append(best_parent)
        selected.sort()
        current_fit = best_fit

    return tuple(selected)


def _normalize_rows(
    rows: list[dict[str, Any]],
    nodes: tuple[str, ...],
) -> list[dict[str, float]]:
    if not isinstance(rows, list):
        raise CausalSpecificationError(
            "rows must be a list"
        )

    if len(rows) < 30:
        raise CausalSpecificationError(
            "constrained discovery requires "
            "at least 30 rows"
        )

    if len(rows) > 100_000:
        raise CausalSpecificationError(
            "row limit exceeded"
        )

    expected = set(nodes)
    normalized: list[
        dict[str, float]
    ] = []

    for index, row in enumerate(rows):
        if (
            not isinstance(row, dict)
            or set(row) != expected
        ):
            raise CausalSpecificationError(
                f"row {index} does not exactly match "
                "the constrained node schema"
            )

        normalized.append(
            {
                node: _finite(
                    f"row {index}.{node}",
                    row[node],
                )
                for node in nodes
            }
        )

    normalized.sort(
        key=lambda row: tuple(
            row[node]
            for node in nodes
        )
    )

    for node in nodes:
        node_mean = sum(
            row[node]
            for row in normalized
        ) / len(normalized)

        variance = sum(
            (
                row[node] - node_mean
            ) ** 2
            for row in normalized
        ) / len(normalized)

        if variance <= 1e-15:
            raise CausalSpecificationError(
                f"node {node} has no usable variance"
            )

    return normalized


class ConstrainedDiscoveryEngine:
    def propose(
        self,
        *,
        rows: list[dict[str, Any]],
        constraints: DiscoveryConstraints,
        graph_id: str,
        evidence_source: EvidenceSource,
        bootstrap_seed: int,
    ) -> DiscoveryProposal:
        if not isinstance(
            constraints,
            DiscoveryConstraints,
        ):
            raise CausalSpecificationError(
                "invalid discovery constraints"
            )

        if not isinstance(
            evidence_source,
            EvidenceSource,
        ):
            raise CausalSpecificationError(
                "invalid evidence source"
            )

        if (
            not isinstance(bootstrap_seed, int)
            or isinstance(
                bootstrap_seed,
                bool,
            )
            or not 0
            <= bootstrap_seed
            < 2**63
        ):
            raise CausalSpecificationError(
                "bootstrap_seed must be a "
                "deployment-owned non-negative integer"
            )

        normalized = _normalize_rows(
            rows,
            constraints.nodes,
        )
        dataset_digest = canonical_digest(
            normalized
        )
        sample_count = len(normalized)
        required = set(
            constraints.required_edges
        )
        optional_edges = tuple(
            edge
            for edge in constraints.allowed_edges
            if edge not in required
        )
        selection_counts = {
            edge: 0
            for edge in optional_edges
        }

        generator = random.Random(
            bootstrap_seed
        )

        for _ in range(
            constraints.bootstrap_rounds
        ):
            bootstrap_rows = [
                normalized[
                    generator.randrange(
                        sample_count
                    )
                ]
                for _ in range(sample_count)
            ]

            for child in constraints.nodes:
                selected = _select_parents(
                    rows=bootstrap_rows,
                    child=child,
                    constraints=constraints,
                )

                for parent in selected:
                    edge = (parent, child)
                    if edge in selection_counts:
                        selection_counts[edge] += 1

        frequencies = {
            edge: (
                selection_counts[edge]
                / constraints.bootstrap_rounds
            )
            for edge in optional_edges
        }

        selected_by_child: dict[
            str,
            tuple[str, ...],
        ] = {}

        for child in constraints.nodes:
            required_parents = sorted(
                parent
                for parent, edge_child
                in required
                if edge_child == child
            )
            stable_candidates = sorted(
                (
                    parent
                    for parent, edge_child
                    in optional_edges
                    if (
                        edge_child == child
                        and frequencies[
                            (parent, child)
                        ]
                        >= constraints.stability_threshold
                    )
                ),
                key=lambda parent: (
                    -frequencies[
                        (parent, child)
                    ],
                    parent,
                ),
            )

            available_slots = (
                constraints.maximum_parents
                - len(required_parents)
            )
            selected_by_child[child] = tuple(
                sorted(
                    (
                        *required_parents,
                        *stable_candidates[
                            :available_slots
                        ],
                    )
                )
            )

        final_fits = {
            child: _fit_linear_model(
                normalized,
                child,
                selected_by_child[child],
                float(constraints.ridge),
            )
            for child in constraints.nodes
        }

        equations = tuple(
            StructuralEquation(
                node=child,
                intercept=(
                    final_fits[
                        child
                    ].intercept
                ),
                parent_weights=(
                    final_fits[
                        child
                    ].weights
                ),
            )
            for child in constraints.nodes
        )

        candidate_graph = CausalGraph(
            graph_id=graph_id,
            version=1,
            nodes=constraints.nodes,
            equations=equations,
            origin=(
                GraphOrigin.CONSTRAINED_CANDIDATE
            ),
            assumption_notes=(
                "Directions are imposed by deployment-owned temporal tiers.",
                "Edges are predictive associations selected by Gaussian BIC and bootstrap stability.",
                "The proposal is not identified causal truth and requires governed review.",
            ),
        )

        evidence_rows: list[
            EdgeEvidence
        ] = []

        for parent, child in (
            constraints.allowed_edges
        ):
            selected = (
                parent
                in selected_by_child[child]
            )

            if (
                parent,
                child,
            ) in required:
                frequency = 1.0
                basis = (
                    "REQUIRED_BY_DOMAIN_CONSTRAINT"
                )
            else:
                frequency = frequencies[
                    (parent, child)
                ]
                basis = (
                    "BOOTSTRAP_STABILITY_SELECTED"
                    if selected
                    else "NOT_SELECTED"
                )

            coefficient = None
            bic_improvement = None

            if selected:
                weight_map = dict(
                    final_fits[child].weights
                )
                coefficient = weight_map[
                    parent
                ]

                without_parent = tuple(
                    item
                    for item in (
                        selected_by_child[
                            child
                        ]
                    )
                    if item != parent
                )
                without_fit = _fit_linear_model(
                    normalized,
                    child,
                    without_parent,
                    float(constraints.ridge),
                )
                bic_improvement = (
                    without_fit.bic
                    - final_fits[child].bic
                )

            evidence_rows.append(
                EdgeEvidence(
                    parent=parent,
                    child=child,
                    selected=selected,
                    selection_frequency=(
                        frequency
                    ),
                    selection_basis=basis,
                    coefficient=coefficient,
                    full_data_bic_improvement=(
                        bic_improvement
                    ),
                )
            )

        return DiscoveryProposal(
            candidate_graph=candidate_graph,
            dataset_digest=dataset_digest,
            constraints_digest=(
                constraints.constraints_digest
            ),
            evidence_source=evidence_source,
            sample_count=sample_count,
            bootstrap_seed=bootstrap_seed,
            bootstrap_rounds=(
                constraints.bootstrap_rounds
            ),
            edge_evidence=tuple(
                evidence_rows
            ),
        )
