import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv('DATABASE_URL')

def get_conn():
    if not DB_URL:
        raise RuntimeError('DATABASE_URL not set in environment')
    return psycopg2.connect(DB_URL)

def fetch_all_accidents():
    conn = get_conn()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute('SELECT * FROM historical_accidents')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# Simple helper to bulk load CSV for testing
def load_sample_csv(path):
    import pandas as pd
    df = pd.read_csv(path, parse_dates=['Start_Time','End_Time'])
    conn = get_conn()
    cur = conn.cursor()
    for _, r in df.iterrows():
        cur.execute(
            'INSERT INTO historical_accidents (source,severity,start_time,end_time,start_lat,start_lng,end_lat,end_lng) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
            (r.Source, int(r.Severity), r.Start_Time, r.End_Time, float(r.Start_Lat), float(r.Start_Lng), float(r.End_Lat), float(r.End_Lng))
        )
    conn.commit()
    cur.close()
    conn.close()

if __name__ == '__main__':
    import sys
    load_sample_csv(sys.argv[1])