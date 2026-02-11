import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine
from app.models import Base
from app.database import DATABASE_URL
from sqlalchemy import text

async def init_db():
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        # Create Tables
        print("Creating tables...")
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
        # Populate Users
        print("Populating users (1M)...")
        await conn.execute(text("INSERT INTO users (username) SELECT 'user_' || generate_series(1, 1000000);"))
        
        # Populate Game Sessions
        print("Populating game sessions (5M)...")
        # Optimized generation for 5M rows
        await conn.execute(text("""
            INSERT INTO game_sessions (user_id, score, game_mode, timestamp)
            SELECT
                floor(random() * 1000000 + 1)::int,
                floor(random() * 10000 + 1)::int,
                CASE WHEN random() > 0.5 THEN 'solo' ELSE 'team' END,
                NOW() - INTERVAL '1 day' * floor(random() * 365)
            FROM generate_series(1, 5000000);
        """))
        
        # Populate Initial Leaderboard
        print("Populating leaderboard...")
        await conn.execute(text("""
            INSERT INTO leaderboard (user_id, total_score, rank)
            SELECT user_id, SUM(score) as total_score, RANK() OVER (ORDER BY SUM(score) DESC)
            FROM game_sessions
            GROUP BY user_id
        """))
        
    print("Database initialization complete.")
    await engine.dispose()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(init_db())
