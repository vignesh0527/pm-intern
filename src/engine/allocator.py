from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pulp

from .config import EngineConfig
from .data import Candidate, Internship
from .scoring import build_score_matrix


def optimize_allocation(
    candidates: List[Candidate],
    internships: List[Internship],
    config: EngineConfig,
) -> List[Tuple[str, str, float]]:
    rng = np.random.default_rng(config.random_seed)

    scores = build_score_matrix(candidates, internships, config)

    # Decision vars x[c,i] in {0,1}
    prob = pulp.LpProblem("PM_Internship_Allocation", pulp.LpMaximize)

    x: Dict[Tuple[str, str], pulp.LpVariable] = {}
    for c in candidates:
        for i in internships:
            x[(c.id, i.id)] = pulp.LpVariable(f"x_{c.id}_{i.id}", lowBound=0, upBound=1, cat=pulp.LpBinary)

    # Objective: maximize total score
    prob += pulp.lpSum(scores[(c.id, i.id)] * x[(c.id, i.id)] for c in candidates for i in internships)

    # Each candidate at most one internship
    for c in candidates:
        prob += pulp.lpSum(x[(c.id, i.id)] for i in internships) <= 1

    # Internship capacity constraints
    for i in internships:
        prob += pulp.lpSum(x[(c.id, i.id)] for c in candidates) <= i.capacity

    # Fairness quotas (optional)
    if config.fairness.enable and config.fairness.min_quota_by_group:
        group_to_candidates: Dict[str, List[Candidate]] = {}
        for c in candidates:
            key = (c.social_group or "").strip().lower()
            if not key:
                continue
            group_to_candidates.setdefault(key, []).append(c)

        for group, min_quota in config.fairness.min_quota_by_group.items():
            normalized = group.strip().lower()
            if normalized not in group_to_candidates:
                continue
            group_cands = group_to_candidates[normalized]
            # Ensure at least min_quota assignments from this group
            prob += (
                pulp.lpSum(x[(c.id, i.id)] for c in group_cands for i in internships) >= int(min_quota)
            )

    # Solve
    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    allocations: List[Tuple[str, str, float]] = []
    for c in candidates:
        for i in internships:
            if pulp.value(x[(c.id, i.id)]) >= 0.99:
                allocations.append((c.id, i.id, scores[(c.id, i.id)]))

    # Tie-break deterministic order
    allocations.sort(key=lambda t: (-t[2], t[0], t[1]))
    return allocations


