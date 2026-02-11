from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, update
from . import models, schemas
from sqlalchemy.dialects.postgresql import insert
from .redis_client import get_redis

async def submit_score(db: AsyncSession, score_data: schemas.ScoreSubmit):
    # 1. Insert into game_sessions
    new_session = models.GameSession(
        user_id=score_data.user_id,
        score=score_data.score,
        game_mode="solo" # Default as per prompt spec not asking for it
    )
    db.add(new_session)
    
    # 2. Update Redis (Real-time Leaderboard)
    try:
        redis_client = await get_redis()
        # Increment total score
        await redis_client.zincrby("leaderboard", score_data.score, str(score_data.user_id))
        # Ensure username is in Redis if not exists? 
        # For simplicity, we assume sync script populated it, or we could fetch from DB and set it.
        # But `submit` endpoint doesn't take username.
    except Exception as e:
        print(f"Redis error: {e}")
    
    # 3. Update Postgres Leaderboard (Atomic Upsert)
    stmt = insert(models.Leaderboard).values(
        user_id=score_data.user_id,
        total_score=score_data.score,
        rank=0 # Placeholder, will be recalculated
    )
    stmt = stmt.on_conflict_do_update(
        index_elements=[models.Leaderboard.user_id],
        set_={
            "total_score": models.Leaderboard.total_score + score_data.score
        }
    )
    await db.execute(stmt)
    await db.commit()
    return new_session

async def get_top_players(db: AsyncSession, limit: int = 10):
    try:
        redis_client = await get_redis()
        # Get top 10 from Redis
        top_entries = await redis_client.zrevrange("leaderboard", 0, limit - 1, withscores=True)
        
        if top_entries:
            # top_entries is [(user_id, score), ...]
            results = []
            for i, (user_id_str, score) in enumerate(top_entries):
                # Fetch username
                username = await redis_client.hget(f"user:{user_id_str}", "username")
                if not username:
                    username = f"User {user_id_str}" # Fallback
                
                results.append(schemas.LeaderboardEntry(
                    user_id=int(user_id_str),
                    username=username,
                    total_score=int(score),
                    rank=i + 1
                ))
            return results
    except Exception as e:
        print(f"Redis fallback to DB: {e}")

    # Fallback to DB if Redis fails or is empty (though specific fallback logic is up to policy)
    # Join with User to get username
    result = await db.execute(
        select(models.Leaderboard, models.User.username)
        .join(models.User, models.Leaderboard.user_id == models.User.id)
        .order_by(desc(models.Leaderboard.total_score))
        .limit(limit)
    )
    # Result rows are (Leaderboard, username)
    rows = result.all()
    return [
        schemas.LeaderboardEntry(
            user_id=row[0].user_id,
            username=row[1],
            total_score=row[0].total_score,
            rank=row[0].rank if row[0].rank else 0 # Handle None if needed
        )
        for row in rows
    ]

async def get_user_rank(db: AsyncSession, user_id: int):
    try:
        redis_client = await get_redis()
        rank = await redis_client.zrevrank("leaderboard", str(user_id))
        if rank is not None:
            return {"user_id": user_id, "rank": rank + 1}
    except Exception as e:
        print(f"Redis fallback to DB: {e}")

    # Fallback/Original Logic
    # Get user's score
    user_entry = await db.execute(select(models.Leaderboard).where(models.Leaderboard.user_id == user_id))
    user_entry = user_entry.scalar_one_or_none()
    
    if not user_entry:
        return None
        
    rank_query = select(func.count()).select_from(models.Leaderboard).where(
        models.Leaderboard.total_score > user_entry.total_score
    )
    rank_result = await db.execute(rank_query)
    rank = rank_result.scalar() + 1
    
    return {"user_id": user_id, "rank": rank}
