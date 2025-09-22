from __future__ import annotations

import argparse
from pathlib import Path

from .allocator import optimize_allocation
from .config import EngineConfig, FairnessConfig, WeightConfig
from .data import read_candidates_csv, read_internships_csv, write_allocations_csv


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="PM Internship Smart Allocation Engine")
    p.add_argument("--candidates", required=True, help="Path to candidates CSV")
    p.add_argument("--internships", required=True, help="Path to internships CSV")
    p.add_argument("--out", required=True, help="Path to write allocations CSV")

    # Weights
    p.add_argument("--w-skill", type=float, default=0.5)
    p.add_argument("--w-qualification", type=float, default=0.2)
    p.add_argument("--w-location", type=float, default=0.1)
    p.add_argument("--w-sector", type=float, default=0.1)
    p.add_argument("--past-penalty", type=float, default=0.1)

    # Fairness
    p.add_argument("--fair", action="store_true", help="Enable fairness quotas")
    p.add_argument(
        "--quota",
        action="append",
        default=[],
        help="Min quota by group as group=min (repeatable), e.g. women=2",
    )
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()


def build_config(args: argparse.Namespace) -> EngineConfig:
    weights = WeightConfig(
        skill=args.w_skill,
        qualification=args.w_qualification,
        location=args.w_location,
        sector=args.w_sector,
        past_participation_penalty=args.past_penalty,
    )

    quotas = {}
    for q in args.quota:
        if "=" in q:
            k, v = q.split("=", 1)
            try:
                quotas[k.strip().lower()] = int(v)
            except Exception:
                continue

    fairness = FairnessConfig(enable=args.fair, min_quota_by_group=quotas)
    return EngineConfig(weights=weights, fairness=fairness, random_seed=args.seed)


def main():
    args = parse_args()
    config = build_config(args)

    candidates = read_candidates_csv(args.candidates)
    internships = read_internships_csv(args.internships)

    allocations = optimize_allocation(candidates, internships, config)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_allocations_csv(args.out, allocations)

    print(f"Wrote {len(allocations)} allocations to {args.out}")


if __name__ == "__main__":
    main()


