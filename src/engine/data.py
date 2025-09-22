from __future__ import annotations

import csv
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

from pydantic import BaseModel, Field, ValidationError, field_validator


class Candidate(BaseModel):
    id: str
    name: Optional[str] = None
    qualification: Optional[str] = None
    # comma-separated list in CSV
    skills: List[str] = Field(default_factory=list)
    # comma-separated preferred sectors (ordered)
    sector_preferences: List[str] = Field(default_factory=list)
    # comma-separated preferred locations (ordered)
    location_preferences: List[str] = Field(default_factory=list)
    # e.g. SC/ST/OBC/EWS/Women/Rural/PwD etc.
    social_group: Optional[str] = None
    # Has the candidate already participated previously? 1/0 or true/false in CSV
    past_participation: bool = False

    @field_validator("skills", "sector_preferences", "location_preferences", mode="before")
    @classmethod
    def parse_csv_list(cls, value):
        if value is None:
            return []
        if isinstance(value, list):
            return [str(v).strip().lower() for v in value if str(v).strip()]
        return [token.strip().lower() for token in str(value).split(",") if token.strip()]

    @field_validator("past_participation", mode="before")
    @classmethod
    def parse_boolish(cls, value):
        if isinstance(value, bool):
            return value
        if value is None:
            return False
        s = str(value).strip().lower()
        return s in {"1", "true", "yes", "y"}


class Internship(BaseModel):
    id: str
    title: Optional[str] = None
    sector: Optional[str] = None
    location: Optional[str] = None
    # comma-separated required skills
    required_skills: List[str] = Field(default_factory=list)
    capacity: int = 1

    @field_validator("required_skills", mode="before")
    @classmethod
    def parse_skills(cls, value):
        if value is None:
            return []
        if isinstance(value, list):
            return [str(v).strip().lower() for v in value if str(v).strip()]
        return [token.strip().lower() for token in str(value).split(",") if token.strip()]

    @field_validator("capacity", mode="before")
    @classmethod
    def parse_int(cls, value):
        try:
            return int(value)
        except Exception:
            return 1


def read_candidates_csv(path: str) -> List[Candidate]:
    items: List[Candidate] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                items.append(Candidate(**row))
            except ValidationError as e:
                raise ValueError(f"Invalid candidate row: {row}\n{e}")
    return items


def read_internships_csv(path: str) -> List[Internship]:
    items: List[Internship] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                items.append(Internship(**row))
            except ValidationError as e:
                raise ValueError(f"Invalid internship row: {row}\n{e}")
    return items


def write_allocations_csv(path: str, allocations: List[Tuple[str, str, float]]):
    # rows: candidate_id, internship_id, score
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "internship_id", "score"])
        for cand_id, intern_id, score in allocations:
            writer.writerow([cand_id, intern_id, f"{score:.4f}"])


