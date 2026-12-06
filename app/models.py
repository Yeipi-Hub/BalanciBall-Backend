from datetime import datetime
from pydantic import BaseModel, Field


# --- Modelos de Autenticación ---
class UserAuthRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=24, examples=["Alex"])
    password: str = Field(..., min_length=4, max_length=64, examples=["123456"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


# --- Modelos de Puntajes ---
class ScoreCreate(BaseModel):
    player_name: str | None = Field(default=None, max_length=24)
    score: int = Field(..., ge=0, examples=[450])
    level_reached: int = Field(..., ge=1, examples=[4])
    duration_sec: float = Field(..., gt=0, examples=[38.5])


class ScoreResponse(BaseModel):
    id: str
    player_name: str
    score: int
    level_reached: int
    duration_sec: float
    created_at: datetime