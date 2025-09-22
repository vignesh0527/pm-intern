from pydantic import BaseModel, Field
from typing import Dict, List, Optional

class WeightConfig(BaseModel):
    skill: float = 0.5
    qualification: float = 0.2
    location: float = 0.1
    sector: float = 0.1
    past_participation_penalty: float = 0.1

class FairnessConfig(BaseModel):
    enable: bool = False
    min_quota_by_group: Dict[str, int] = Field(default_factory=dict)

class EngineConfig(BaseModel):
    weights: WeightConfig = WeightConfig()
    fairness: FairnessConfig = FairnessConfig()
    random_seed: Optional[int] = 42
