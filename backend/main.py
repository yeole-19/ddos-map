from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from pathlib import Path
import joblib
import pandas as pd
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from scheduler_job import refresh_threat_data

DB_PATH = Path(__file__).resolve().parent/"ddos_data.db"
MODEL_PATH = Path(__file__).resolve().parent/"risk_model.joblib"

model = joblib.load(MODEL_PATH)

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = BackgroundScheduler()
    scheduler.add_job(refresh_threat_data, "interval", hours=6)
    scheduler.start()
    print("[Scheduler] Started - refreshing every 6 hours.")
    yield
    scheduler.shutdown()
    print("[Scheduler] Shut down.")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Swap "*" with actual frontend domain before deploying
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

def get_db_connection():
    connect = sqlite3.connect(DB_PATH)
    connect.row_factory = sqlite3.Row
    return connect

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/attacks")
async def get_attacks(limit: int = 500):
    connect = None
    lst = []
    try:
        connect = get_db_connection()
        query = '''SELECT ip_address, country_code, abuse_score, last_reported_at, latitude, longitude, COALESCE(city, 'Unknown') AS city FROM abuseData
                WHERE latitude IS NOT NULL AND longitude IS NOT NULL LIMIT ?'''

        cursor = connect.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(query, (limit,))
        rows = cursor.fetchall()
        if not rows:
            return []
        lst = [dict(row) for row in rows]
        cursor.close()
        df = pd.DataFrame(lst)

        dt = pd.to_datetime(df["last_reported_at"], errors="coerce")
        features = df[["latitude", "longitude", "country_code"]].copy()
        features["hour"] = dt.dt.hour
        features["day_of_week"] = dt.dt.day_of_week

        df["is_anomaly"] = model.predict(features).astype(int)
        return df.to_dict(orient="records")

    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if connect:
            connect.close()
            print("The SQLite connection is closed.")
    return lst

@app.get("/trends")
async def get_trends():
    connect = None
    lst = []
    try:
        connect = get_db_connection()
        query = '''SELECT country_code, country_name, rank, attack_share FROM cloudflareData ORDER BY rank ASC'''

        cursor = connect.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(query)
        rows = cursor.fetchall()
        lst = [dict(row) for row in rows]
        cursor.close()

    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if connect:
            connect.close()
            print("The SQLite connection is closed.")
    return lst