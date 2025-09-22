from __future__ import annotations

from typing import Dict, List, Tuple

from .config import EngineConfig
from .data import Candidate, Internship


def jaccard_similarity(a: List[str], b: List[str]) -> float:
    set_a = set([s.lower() for s in a])
    set_b = set([s.lower() for s in b])
    if not set_a and not set_b:
        return 0.0
    return len(set_a & set_b) / float(len(set_a | set_b))


def preference_score(item: str, ordered_prefs: List[str]) -> float:
    # Higher score for higher preference rank
    ordered = [p.lower() for p in ordered_prefs]
    try:
        idx = ordered.index(item.lower())
        # 1.0 for first choice, then decreasing
        return max(0.0, 1.0 - (idx * 0.25))
    except ValueError:
        return 0.0


def compute_candidate_internship_score(
    candidate: Candidate,
    internship: Internship,
    config: EngineConfig,
) -> float:
    w = config.weights

    skill_sim = jaccard_similarity(candidate.skills, internship.required_skills)
    qualification_match = 1.0 if (candidate.qualification and candidate.qualification.lower() in (internship.title or "").lower()) else 0.0

    location_pref = preference_score(internship.location or "", candidate.location_preferences)
    sector_pref = preference_score(internship.sector or "", candidate.sector_preferences)

    past_penalty = w.past_participation_penalty if candidate.past_participation else 0.0

    base = (
        w.skill * skill_sim
        + w.qualification * qualification_match
        + w.location * location_pref
        + w.sector * sector_pref
    )

    score = max(0.0, base - past_penalty)
    return score


def build_score_matrix(
    candidates: List[Candidate],
    internships: List[Internship],
    config: EngineConfig,
) -> Dict[Tuple[str, str], float]:
    scores: Dict[Tuple[str, str], float] = {}
    for c in candidates:
        for i in internships:
            scores[(c.id, i.id)] = compute_candidate_internship_score(c, i, config)
    return scores


