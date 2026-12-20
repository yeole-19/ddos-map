import sqlite3
from pathlib import Path
import pandas as pd
import joblib
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import IsolationForest

DB_PATH = Path(__file__).resolve().parent / "ddos_data.db"

connect = None
try:
    connect = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM abuseData", connect)
except sqlite3.Error as error:
    print("Error while connecting to SQL:", error)
finally:
    if connect:
        connect.close()
        print("Connection closed.")

df = df.dropna(subset=["latitude", "longitude"]).copy()

df["last_reported_at"] = pd.to_datetime(df["last_reported_at"], errors="coerce")

df["hour"] = df["last_reported_at"].dt.hour
df["day_of_week"] = df["last_reported_at"].dt.day_of_week

X = df[["latitude", "longitude", "hour", "day_of_week", "country_code"]]

ct = ColumnTransformer(transformers=[("cat", OneHotEncoder(handle_unknown="ignore"), ["country_code"])], remainder="passthrough")

pipeline = Pipeline([("preprocessor", ct), ("model", IsolationForest(contamination=0.05, random_state=42))])

model = pipeline.fit(X)
df["is_anomaly"] = pipeline.predict(X)

print(df["is_anomaly"].value_counts())
print(df[df["is_anomaly"] == -1].head(10))

MODEL_PATH = Path(__file__).resolve().parent / "risk_model.joblib"
joblib.dump(pipeline, MODEL_PATH)
print(f"Saved model to {MODEL_PATH}")