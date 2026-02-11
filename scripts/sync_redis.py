import asyncio
import os
import sys
import time

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.database import DATABASE_URL
import redis.asyncio as redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

async def sync_data():
    print("Connecting to Database and Redis...")
    engine = create_async_engine(DATABASE_URL, echo=False)
    r = redis.from_url(REDIS_URL, decode_responses=True)
    
    print("Fetching leaderboard data from Postgres...")
    async with engine.connect() as conn:
        # Fetch user_id and total_score
        # We also need usernames for the display, storing them in a hash or appending to value?
        # Standard pattern: 
        # ZSET 'leaderboard' -> score, user_id
        # HASH 'users:{user_id}' -> username
        
        result = await conn.execute(text("""
            SELECT l.user_id, l.total_score, u.username 
            FROM leaderboard l
            JOIN users u ON l.user_id = u.id
        """))
        rows = result.fetchall()
        
    print(f"Syncing {len(rows)} records to Redis...")
    
    pipeline = r.pipeline()
    batch_size = 10000
    count = 0
    
    start_time = time.time()
    
    for row in rows:
        user_id = str(row.user_id)
        score = row.total_score
        username = row.username
        
        # Add to Sorted Set
        pipeline.zadd("leaderboard", {user_id: score})
        
        # Add to User Hash (for name lookup)
        pipeline.hset(f"user:{user_id}", mapping={"username": username})
        
        count += 1
        if count % batch_size == 0:
            await pipeline.execute()
            print(f"Synced {count} records...")
            
    # Execute remaining
    await pipeline.execute()
    
    end_time = time.time()
    print(f"Sync complete! {count} records in {end_time - start_time:.2f} seconds.")
    
    await r.close()
    await engine.dispose()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(sync_data())
