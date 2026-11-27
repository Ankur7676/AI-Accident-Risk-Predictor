import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

# --- DB CONNECTION ---
conn = psycopg2.connect(
    host="localhost",
    port="5432",
    user="accident_user",
    password="accident_pass",
    dbname="accident_db"
)
cur = conn.cursor()

print("Connected to DB")

# ----------------------------
# LOAD CSV WITH CORRECT PARSER
# ----------------------------
print("\nLoading merged dataset...")

df = pd.read_csv(
    "data/final_merged_accidents.csv",
    delimiter=",",
    quotechar='"',
    encoding="utf-8-sig",
    low_memory=False
)

print("Rows found before cleaning:", len(df))
print("Columns detected:", df.columns.tolist())

# ----------------------------
# REMOVE INVALID ROWS
# ----------------------------
df = df[df["Accident_Index"].notna()]
print("Rows after cleaning missing Accident_Index:", len(df))

# ----------------------------
# FIX DATE FORMAT
# ----------------------------
df["Date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")

# ----------------------------
# PREPARE DATA
# ----------------------------
rows = []

for _, r in df.iterrows():
    rows.append((
        r["Accident_Index"],
        "UK",
        r.get("Accident_Severity", 1),
        r.get("Date"),
        r.get("latitude", None),
        r.get("longitude", None),
        None,
        None
    ))

sql = """
INSERT INTO historical_accidents
(accident_id, source, severity, start_time, start_lat, start_lng,
 end_lat, end_lng)
VALUES %s
"""

print("\nInserting records...")
execute_values(cur, sql, rows)

conn.commit()
cur.close()
conn.close()

print("\n✔ ALL ACCIDENT RECORDS INSERTED SUCCESSFULLY!")
