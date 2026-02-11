import requests
import random
import time
import threading

API_BASE_URL = "http://localhost:8000/api/leaderboard"

def submit_score(user_id):
    try:
        score = random.randint(100, 10000)
        requests.post(f"{API_BASE_URL}/submit", json={"user_id": user_id, "score": score})
    except Exception as e:
        print(f"Error submitting score: {e}")

def get_top_players():
    try:
        response = requests.get(f"{API_BASE_URL}/top")
        print(f"Top Players: {len(response.json())}")
    except Exception as e:
        print(f"Error fetching top: {e}")

def get_user_rank(user_id):
    try:
        response = requests.get(f"{API_BASE_URL}/rank/{user_id}")
        # print(f"Rank for {user_id}: {response.json()}")
    except Exception as e:
        # 404 is expected if user not in leaderboard yet/often
        pass

def simulate_user(user_id):
    while True:
        submit_score(user_id)
        if random.random() < 0.1: # 10% chance to check top
            get_top_players()
        if random.random() < 0.2: # 20% chance to check rank
            get_user_rank(user_id)
        time.sleep(random.uniform(0.5, 5))

if __name__ == "__main__":
    print("Starting simulation with 50 concurrent users...")
    threads = []
    for i in range(50):
        # Pick random user_ids from the 1M range
        user_id = random.randint(1, 1000000)
        t = threading.Thread(target=simulate_user, args=(user_id,))
        t.daemon = True
        t.start()
        threads.append(t)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping simulation.")
