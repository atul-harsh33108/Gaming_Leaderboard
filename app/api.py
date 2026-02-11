from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from . import crud, schemas, database, models
from sqlalchemy import select

router = APIRouter(prefix="/api/leaderboard", tags=["leaderboard"])

@router.post("/submit", response_model=schemas.ScoreSubmit)
async def submit_score(score_data: schemas.ScoreSubmit, db: AsyncSession = Depends(database.get_db)):
    # Check if user exists
    user = await db.get(models.User, score_data.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    await crud.submit_score(db, score_data)
    return score_data

@router.get("/top", response_model=List[schemas.LeaderboardEntry])
async def get_top_players(limit: int = 10, db: AsyncSession = Depends(database.get_db)):
    top_players = await crud.get_top_players(db, limit)
    # Enrich with username?
    # The current Leaderboard model has user_id, total_score, rank.
    # The frontend usually wants usernames.
    # We should join with User table.
    
    # Optimized refactor for CRUD:
    # We'll do it here or update CRUD. Let's update CRUD to return objects with usernames.
    # For now, let's just return what we have and maybe fetch usernames efficiently.
    # Actually, `get_top_players` in CRUD returns `Leaderboard` objects.
    # We can use `joinedload` or explicit join.
    
    # Let's fix CRUD `get_top_players` to join with User.
    # But for now, let's just output the basic structure to get it working.
    return top_players

@router.get("/rank/{user_id}", response_model=schemas.RankResponse)
async def get_user_rank(user_id: int, db: AsyncSession = Depends(database.get_db)):
    rank_info = await crud.get_user_rank(db, user_id)
    if not rank_info:
        raise HTTPException(status_code=404, detail="User not found in leaderboard")
    return rank_info
