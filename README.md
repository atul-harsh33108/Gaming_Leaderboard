# Gaming Leaderboard System 🏆

A high-performance gaming leaderboard API built with **FastAPI**, **PostgreSQL**, and **Redis**. Designed to handle millions of records with real-time ranking capabilities.

## 🚀 Features
-   **Real-time Leaderboard**: Instant updates using Redis Sorted Sets (`ZSET`).
-   **Massive Scale**: Optimized for millions of users (tested with 1M users, 5M scores).
-   **Dual-Write Architecture**: Writes to Redis (for speed) and PostgreSQL (for durability).
-   **React Frontend**: Live-updating dashboard (Setup pending final CSS tweaks).
-   **Dockerized**: Full environment (DB, Cache, API) reachable via Docker Compose.

## 🛠️ Tech Stack
-   **Backend**: Python, FastAPI, SQLAlchemy (Async)
-   **Database**: PostgreSQL 15, Redis 7
-   **Frontend**: React, Vite, TailwindCSS
-   **Monitoring**: New Relic (Integrated)

## 📦 Setup & Installation

### Prerequisites
-   Docker & Docker Compose
-   Python 3.12+
-   Node.js 18+

### 1. Start Infrastructure
Start PostgreSQL and Redis containers:
```bash
docker compose up -d
```

### 2. Backend Setup
Create virtual environment and install dependencies:
```bash
# Windows
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Initialize the database (Population takes ~2-5 mins for 5M records):
```bash
python scripts/init_db.py
```

Start the API server:
```bash
uvicorn app.main:app --reload
```
API will be available at `http://localhost:8000`.
Swagger Docs: `http://localhost:8000/docs`

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

## ⚡ Performance Optimization
This project uses a hybrid approach for low-latency leaderboards:
1.  **Read Path**: `GET /top` and `GET /rank` fetch directly from **Redis** (<1ms response).
2.  **Write Path**: `POST /submit` updates **Redis** immediately and **PostgreSQL** asynchronously/atomically.
3.  **Sync**: `scripts/sync_redis.py` migrates existing SQL data to Redis for warm-up.

To run the load simulation:
```bash
python simulation.py
```

## 📚 API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/leaderboard/top` | Get top 10 players (Redis) |
| `POST` | `/api/leaderboard/submit` | Submit a score {user_id, score} |
| `GET` | `/api/leaderboard/rank/{id}` | Get specific user rank (Redis) |
