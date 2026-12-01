from datetime import datetime
from pydantic import BaseModel, Field


class ScoreCreate(BaseModel):
    player_name: str = Field(..., min_length=1, max_length=24, examples=["Alex"])
    score: int = Field(..., ge=0, examples=[450])
    level_reached: int = Field(..., ge=1, examples=[4])
    duration_sec: float = Field(..., gt=0, examples=[38.5])


class ScoreResponse(ScoreCreate):
    id: str
    created_at: datetime