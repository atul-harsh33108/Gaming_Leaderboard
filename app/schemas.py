from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    join_date: datetime

    class Config:
        from_attributes = True

class ScoreSubmit(BaseModel):
    user_id: int
    score: int
    # game_mode is optional in the prompt's submit API, but required in DB.
    # We'll default it or ask user to provide it. The prompt says "Accepts user_id and score".
    # We can default to 'solo' for now.

class LeaderboardEntry(BaseModel):
    user_id: int
    username: Optional[str] = None # Enriched field
    total_score: int
    rank: int

    class Config:
        from_attributes = True

class RankResponse(BaseModel):
    user_id: int
    rank: int
