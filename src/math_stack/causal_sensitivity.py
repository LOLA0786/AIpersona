"""Governed structural-causal sensitivity analysis.

This module evaluates explicitly declared linear mean structural causal
models. It does not discover causality from observational data and does
not authorize commercial forecasts.

Model-generated or constrained alternative graphs remain proposals only.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .observed_evidence import canonical_digest


CAUSAL_GRAPH_SPEC = "aipersona-causal-graph/1.0"
CAUSAL_QUESTION_SPEC = "aipersona-causal-question/1.0"
CAUSAL_SENSITIVITY_SPEC = (
    "aipersona-causal-sensitivity/1.0"
)

_GRAPH_ID_PATTERN = re.compile(
    r"^cgraph_[a-zA-Z0-9_-]{4,80}$"
)
_QUESTION_ID_PATTERN = re.compile(
    r"^cq_[a-zA-Z0-9_-]{4,80}$"
)
_NODE_PATTERN = re.compile(
    r"^[a-z][a-z0-9_]{1,63}$"
)
_DIGEST_PATTERN = re.compile(
    r"^sha256:[a-f0-9]{64}$"
)


class CausalSpecificationError(ValueError):
    """Raised when a causal artifact fails validation."""


class GraphOrigin(str, Enum):
    DOMAIN_DECLARED = "DOMAIN_DECLARED"
    CONSTRAINED_CANDIDATE = "CONSTRAINED_CANDIDATE"
    MODEL_PROPOSED = "MODEL_PROPOSED"


class EdgeOperation(str, Enum):
    UPSERT = "UPSERT"
    REMOVE = "REMOVE"


def _validate_node(
    field_name: str,
    value: str,
) -> None:
    if not _NODE_PATTERN.fullmatch(value):
        raise CausalSpecificationError(
            f"{field_name} is not a valid causal node"
        )


def _finite_number(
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


@dataclass(frozen=True)
class StructuralEquation:
    """Mean structural equation: node = intercept + sum(weight*parent)."""

    node: str
    intercept: float
    parent_weights: tuple[
        tuple[str, float],
        ...,
    ] = ()

    def __post_init__(self) -> None:
        _validate_node("equation node", self.node)
        _finite_number(
            f"{self.node}.intercept",
            self.intercept,
        )

        if not isinstance(
            self.parent_weights,
            tuple,
        ):
            raise CausalSpecificationError(
                "parent_weights must be an immutable tuple"
            )

        parents: list[str] = []

        for item in self.parent_weights:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
            ):
                raise CausalSpecificationError(
                    "each parent weight must be a "
                    "(parent, weight) tuple"
                )

            parent, weight = item
            _validate_node(
                f"{self.node}.parent",
                parent,
            )
            numeric_weight = _finite_number(
                f"{parent}->{self.node}",
                weight,
            )

            if abs(numeric_weight) > 100.0:
                raise CausalSpecificationError(
                    "structural coefficient exceeds "
                    "the governed numeric limit"
                )

            parents.append(parent)

        if len(set(parents)) != len(parents):
            raise CausalSpecificationError(
                f"{self.node} has duplicate parents"
            )

        if parents != sorted(parents):
            raise CausalSpecificationError(
                f"{self.node} parents must be sorted"
            )

        if self.node in parents:
            raise CausalSpecificationError(
                "self-causal edges are forbidden"
            )

    def to_payload(self) -> dict[str, Any]:
        return {
            "node": self.node,
            "intercept": float(self.intercept),
            "parent_weights": [
                {
                    "parent": parent,
                    "weight": float(weight),
                }
                for parent, weight
                in self.parent_weights
            ],
        }


@dataclass(frozen=True)
class CausalGraph:
    graph_id: str
    version: int
    nodes: tuple[str, ...]
    equations: tuple[
        StructuralEquation,
        ...,
    ]
    origin: GraphOrigin
    assumption_notes: tuple[str, ...]
    previous_graph_digest: str | None = None

    def __post_init__(self) -> None:
        if not _GRAPH_ID_PATTERN.fullmatch(
            self.graph_id
        ):
            raise CausalSpecificationError(
                "invalid graph_id"
            )

        if (
            not isinstance(self.version, int)
            or isinstance(self.version, bool)
            or self.version < 1
        ):
            raise CausalSpecificationError(
                "graph version must be a positive integer"
            )

        if (
            not isinstance(self.nodes, tuple)
            or len(self.nodes) < 2
        ):
            raise CausalSpecificationError(
                "graph requires at least two nodes"
            )

        for node in self.nodes:
            _validate_node("graph node", node)

        if (
            len(set(self.nodes)) != len(self.nodes)
            or list(self.nodes) != sorted(self.nodes)
        ):
            raise CausalSpecificationError(
                "graph nodes must be unique and sorted"
            )

        if not isinstance(self.equations, tuple):
            raise CausalSpecificationError(
                "equations must be an immutable tuple"
            )

        equation_nodes = tuple(
            equation.node
            for equation in self.equations
        )

        if equation_nodes != self.nodes:
            raise CausalSpecificationError(
                "equations must occur once in sorted node order"
            )

        node_set = set(self.nodes)
        for equation in self.equations:
            for parent, _ in equation.parent_weights:
                if parent not in node_set:
                    raise CausalSpecificationError(
                        f"unknown parent {parent}"
                    )

        if not isinstance(
            self.origin,
            GraphOrigin,
        ):
            raise CausalSpecificationError(
                "invalid graph origin"
            )

        if (
            not isinstance(
                self.assumption_notes,
                tuple,
            )
            or not self.assumption_notes
        ):
            raise CausalSpecificationError(
                "at least one assumption note is required"
            )

        for note in self.assumption_notes:
            if (
                not isinstance(note, str)
                or not note.strip()
                or len(note) > 500
            ):
                raise CausalSpecificationError(
                    "assumption notes must contain "
                    "1-500 characters"
                )

        if (
            self.previous_graph_digest is not None
            and not _DIGEST_PATTERN.fullmatch(
                self.previous_graph_digest
            )
        ):
            raise CausalSpecificationError(
                "invalid previous_graph_digest"
            )

        _topological_order(self)

    @property
    def equation_map(
        self,
    ) -> dict[str, StructuralEquation]:
        return {
            equation.node: equation
            for equation in self.equations
        }

    def to_payload(self) -> dict[str, Any]:
        return {
            "graph_spec": CAUSAL_GRAPH_SPEC,
            "graph_id": self.graph_id,
            "version": self.version,
            "nodes": list(self.nodes),
            "equations": [
                equation.to_payload()
                for equation in self.equations
            ],
            "origin": self.origin.value,
            "assumption_notes": list(
                self.assumption_notes
            ),
            "previous_graph_digest": (
                self.previous_graph_digest
            ),
            "identification_status": (
                "STRUCTURAL_ASSUMPTION_ONLY"
            ),
            "execution_authority": "NONE",
        }

    @property
    def graph_digest(self) -> str:
        return canonical_digest(
            self.to_payload()
        )


def _topological_order(
    graph: CausalGraph,
) -> tuple[str, ...]:
    equations = graph.equation_map
    indegree = {
        node: len(
            equations[node].parent_weights
        )
        for node in graph.nodes
    }
    children = {
        node: []
        for node in graph.nodes
    }

    for equation in graph.equations:
        for parent, _ in equation.parent_weights:
            children[parent].append(
                equation.node
            )

    ready = sorted(
        node
        for node, degree in indegree.items()
        if degree == 0
    )
    ordered: list[str] = []

    while ready:
        node = ready.pop(0)
        ordered.append(node)

        for child in sorted(children[node]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()

    if len(ordered) != len(graph.nodes):
        raise CausalSpecificationError(
            "causal graph contains a directed cycle"
        )

    return tuple(ordered)


def evaluate_do_mean(
    graph: CausalGraph,
    interventions: dict[str, float],
) -> dict[str, float]:
    """Evaluate mean structural responses under do(interventions)."""

    if not isinstance(interventions, dict):
        raise CausalSpecificationError(
            "interventions must be an object"
        )

    normalized: dict[str, float] = {}

    for node, value in interventions.items():
        if node not in graph.nodes:
            raise CausalSpecificationError(
                f"intervention references unknown node {node}"
            )
        normalized[node] = _finite_number(
            f"do({node})",
            value,
        )

    equations = graph.equation_map
    values: dict[str, float] = {}

    for node in _topological_order(graph):
        if node in normalized:
            values[node] = normalized[node]
            continue

        equation = equations[node]
        value = float(equation.intercept)

        for parent, weight in (
            equation.parent_weights
        ):
            value += (
                float(weight)
                * values[parent]
            )

        if not math.isfinite(value):
            raise CausalSpecificationError(
                "structural response became non-finite"
            )

        values[node] = value

    return values


@dataclass(frozen=True)
class EdgeChange:
    parent: str
    child: str
    operation: EdgeOperation
    weight: float | None = None

    def __post_init__(self) -> None:
        _validate_node("edge parent", self.parent)
        _validate_node("edge child", self.child)

        if self.parent == self.child:
            raise CausalSpecificationError(
                "self-causal edge change is forbidden"
            )

        if not isinstance(
            self.operation,
            EdgeOperation,
        ):
            raise CausalSpecificationError(
                "invalid edge operation"
            )

        if self.operation is EdgeOperation.REMOVE:
            if self.weight is not None:
                raise CausalSpecificationError(
                    "REMOVE must not contain a weight"
                )
        else:
            if self.weight is None:
                raise CausalSpecificationError(
                    "UPSERT requires a weight"
                )
            _finite_number(
                "edge-change weight",
                self.weight,
            )


def propose_graph_alternative(
    *,
    base_graph: CausalGraph,
    graph_id: str,
    changes: tuple[EdgeChange, ...],
    assumption_note: str,
) -> CausalGraph:
    """Create a digest-bound proposal without mutating the base graph."""

    if not isinstance(changes, tuple) or not changes:
        raise CausalSpecificationError(
            "at least one edge change is required"
        )

    if (
        not isinstance(assumption_note, str)
        or not assumption_note.strip()
        or len(assumption_note) > 500
    ):
        raise CausalSpecificationError(
            "alternative assumption note is invalid"
        )

    changed_pairs: set[tuple[str, str]] = set()
    equations = {
        node: {
            parent: float(weight)
            for parent, weight
            in equation.parent_weights
        }
        for node, equation
        in base_graph.equation_map.items()
    }

    for change in changes:
        pair = (
            change.parent,
            change.child,
        )
        if pair in changed_pairs:
            raise CausalSpecificationError(
                "duplicate edge change"
            )
        changed_pairs.add(pair)

        if (
            change.parent not in base_graph.nodes
            or change.child not in base_graph.nodes
        ):
            raise CausalSpecificationError(
                "edge change references unknown node"
            )

        child_parents = equations[
            change.child
        ]

        if change.operation is EdgeOperation.REMOVE:
            if change.parent not in child_parents:
                raise CausalSpecificationError(
                    "cannot remove an absent edge"
                )
            del child_parents[change.parent]
        else:
            child_parents[change.parent] = float(
                change.weight
            )

    new_equations = tuple(
        StructuralEquation(
            node=node,
            intercept=(
                base_graph.equation_map[
                    node
                ].intercept
            ),
            parent_weights=tuple(
                sorted(
                    equations[node].items()
                )
            ),
        )
        for node in base_graph.nodes
    )

    # Compare structural content before artifact metadata changes.
    # A new ID, version, note, or provenance digest must not make
    # unchanged equations appear to be a new causal alternative.
    if new_equations == base_graph.equations:
        raise CausalSpecificationError(
            "alternative graph is a no-op"
        )

    alternative = CausalGraph(
        graph_id=graph_id,
        version=base_graph.version + 1,
        nodes=base_graph.nodes,
        equations=new_equations,
        origin=GraphOrigin.CONSTRAINED_CANDIDATE,
        assumption_notes=(
            *base_graph.assumption_notes,
            assumption_note.strip(),
        ),
        previous_graph_digest=(
            base_graph.graph_digest
        ),
    )

    if (
        alternative.graph_digest
        == base_graph.graph_digest
    ):
        raise CausalSpecificationError(
            "alternative graph is a no-op"
        )

    return alternative


@dataclass(frozen=True)
class CausalQuestion:
    question_id: str
    treatment: str
    outcome: str
    low_value: float
    high_value: float
    context_interventions: tuple[
        tuple[str, float],
        ...,
    ] = ()

    def __post_init__(self) -> None:
        if not _QUESTION_ID_PATTERN.fullmatch(
            self.question_id
        ):
            raise CausalSpecificationError(
                "invalid causal question_id"
            )

        _validate_node(
            "question treatment",
            self.treatment,
        )
        _validate_node(
            "question outcome",
            self.outcome,
        )

        if self.treatment == self.outcome:
            raise CausalSpecificationError(
                "treatment and outcome must differ"
            )

        low = _finite_number(
            "low_value",
            self.low_value,
        )
        high = _finite_number(
            "high_value",
            self.high_value,
        )

        if high <= low:
            raise CausalSpecificationError(
                "high_value must exceed low_value"
            )

        if not isinstance(
            self.context_interventions,
            tuple,
        ):
            raise CausalSpecificationError(
                "context_interventions must be a tuple"
            )

        context_nodes: list[str] = []
        for node, value in (
            self.context_interventions
        ):
            _validate_node(
                "context intervention",
                node,
            )
            _finite_number(
                f"context do({node})",
                value,
            )

            if node in {
                self.treatment,
                self.outcome,
            }:
                raise CausalSpecificationError(
                    "context cannot intervene on "
                    "treatment or outcome"
                )
            context_nodes.append(node)

        if (
            len(set(context_nodes))
            != len(context_nodes)
            or context_nodes != sorted(context_nodes)
        ):
            raise CausalSpecificationError(
                "context interventions must be "
                "unique and sorted"
            )

    def to_payload(self) -> dict[str, Any]:
        return {
            "question_spec": CAUSAL_QUESTION_SPEC,
            "question_id": self.question_id,
            "treatment": self.treatment,
            "outcome": self.outcome,
            "contrast": {
                "low": float(self.low_value),
                "high": float(self.high_value),
            },
            "context_interventions": [
                {
                    "node": node,
                    "value": float(value),
                }
                for node, value
                in self.context_interventions
            ],
            "estimand": (
                "TOTAL_EFFECT_UNDER_DO_OPERATOR"
            ),
        }

    @property
    def question_digest(self) -> str:
        return canonical_digest(
            self.to_payload()
        )


class CausalSensitivityEngine:
    def __init__(
        self,
        *,
        zero_tolerance: float = 1e-12,
    ):
        tolerance = _finite_number(
            "zero_tolerance",
            zero_tolerance,
        )
        if tolerance <= 0:
            raise CausalSpecificationError(
                "zero_tolerance must be positive"
            )
        self.zero_tolerance = tolerance

    def analyze(
        self,
        *,
        question: CausalQuestion,
        graphs: tuple[CausalGraph, ...],
    ) -> dict[str, Any]:
        if (
            not isinstance(graphs, tuple)
            or len(graphs) < 2
        ):
            raise CausalSpecificationError(
                "sensitivity analysis requires "
                "at least two graphs"
            )

        graph_keys = [
            (
                graph.graph_id,
                graph.version,
            )
            for graph in graphs
        ]
        graph_digests = [
            graph.graph_digest
            for graph in graphs
        ]

        if len(set(graph_keys)) != len(graph_keys):
            raise CausalSpecificationError(
                "duplicate graph identity"
            )

        if (
            len(set(graph_digests))
            != len(graph_digests)
        ):
            raise CausalSpecificationError(
                "duplicate graph artifact"
            )

        reference_nodes = graphs[0].nodes
        for graph in graphs:
            if graph.nodes != reference_nodes:
                raise CausalSpecificationError(
                    "all alternative graphs must "
                    "use the same node universe"
                )

            for node in (
                question.treatment,
                question.outcome,
            ):
                if node not in graph.nodes:
                    raise CausalSpecificationError(
                        f"question node {node} "
                        "is absent from graph"
                    )

            for node, _ in (
                question.context_interventions
            ):
                if node not in graph.nodes:
                    raise CausalSpecificationError(
                        f"context node {node} "
                        "is absent from graph"
                    )

        context = dict(
            question.context_interventions
        )
        graph_results: list[
            dict[str, Any]
        ] = []

        for graph in sorted(
            graphs,
            key=lambda item: (
                item.graph_id,
                item.version,
                item.graph_digest,
            ),
        ):
            low_interventions = {
                **context,
                question.treatment: float(
                    question.low_value
                ),
            }
            high_interventions = {
                **context,
                question.treatment: float(
                    question.high_value
                ),
            }

            low_response = evaluate_do_mean(
                graph,
                low_interventions,
            )[question.outcome]
            high_response = evaluate_do_mean(
                graph,
                high_interventions,
            )[question.outcome]

            contrast = (
                high_response - low_response
            )
            per_unit_effect = contrast / (
                float(question.high_value)
                - float(question.low_value)
            )

            graph_results.append(
                {
                    "graph_id": graph.graph_id,
                    "graph_version": (
                        graph.version
                    ),
                    "graph_digest": (
                        graph.graph_digest
                    ),
                    "graph_origin": (
                        graph.origin.value
                    ),
                    "outcome_under_low_do": (
                        low_response
                    ),
                    "outcome_under_high_do": (
                        high_response
                    ),
                    "contrast_effect": contrast,
                    "per_unit_effect": (
                        per_unit_effect
                    ),
                }
            )

        effects = [
            row["per_unit_effect"]
            for row in graph_results
        ]
        minimum = min(effects)
        maximum = max(effects)
        tolerance = self.zero_tolerance

        if all(
            effect > tolerance
            for effect in effects
        ):
            robustness = "POSITIVE_SIGN_STABLE"
        elif all(
            effect < -tolerance
            for effect in effects
        ):
            robustness = "NEGATIVE_SIGN_STABLE"
        elif all(
            abs(effect) <= tolerance
            for effect in effects
        ):
            robustness = "NEAR_ZERO_ALL_GRAPHS"
        else:
            robustness = "SIGN_OR_NULL_UNSTABLE"

        graph_set_digest = canonical_digest(
            sorted(graph_digests)
        )

        result = {
            "sensitivity_spec": (
                CAUSAL_SENSITIVITY_SPEC
            ),
            "question_digest": (
                question.question_digest
            ),
            "graph_set_digest": (
                graph_set_digest
            ),
            "graph_count": len(graphs),
            "model_proposed_graph_count": sum(
                graph.origin
                is GraphOrigin.MODEL_PROPOSED
                for graph in graphs
            ),
            "effects": graph_results,
            "per_unit_effect_interval": {
                "minimum": minimum,
                "maximum": maximum,
                "width": maximum - minimum,
            },
            "robustness": robustness,
            "identification_status": (
                "NOT_IDENTIFIED_FROM_OBSERVED_DATA"
            ),
            "interpretation_scope": (
                "DECLARED_LINEAR_MEAN_SCMS_ONLY"
            ),
            "causal_claim_allowed": False,
            "commercial_forecast_status": (
                "BLOCKED_PENDING_REAL_IDENTIFICATION"
            ),
            "model_proposals_have_authority": False,
            "privatevault_authorization_status": (
                "NOT_EVALUATED"
            ),
            "human_review_required": True,
            "decision_use": (
                "SENSITIVITY_REVIEW_ONLY"
            ),
        }
        result["analysis_digest"] = (
            canonical_digest(result)
        )
        return result
