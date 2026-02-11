from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import router
from dotenv import load_dotenv
import newrelic.agent

# Initialize New Relic if config exists
try:
    newrelic.agent.initialize('newrelic.ini')
except:
    pass # Skip if not configured

load_dotenv()

app = FastAPI(title="Gaming Leaderboard API")

# CORS for Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, specify exact origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
