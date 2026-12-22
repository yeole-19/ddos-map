import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent/"ddos_path.db"

# Initializing the database
def init_db():
    sqliteConnection = None

    try:
        sqliteConnection = sqlite3.connect(DB_PATH)
        abuse_table_query = '''CREATE TABLE IF NOT EXISTS abuseData (
                                    ip_address TEXT PRIMARY KEY,
                                    country_code TEXT,
                                    abuse_score INTEGER,
                                    last_reported_at TEXT,
                                    latitude REAL,
                                    longitude REAL,
                                    city TEXT);'''

        cloudflare_table_query = '''CREATE TABLE IF NOT EXISTS cloudflareData (
                                    country_code TEXT PRIMARY KEY,
                                    country_name TEXT,
                                    rank INTEGER,
                                    attack_share REAL);'''
        
        cursor = sqliteConnection.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(abuse_table_query)
        cursor.execute(cloudflare_table_query)
        sqliteConnection.commit()
        print("SQLite table created.")

        cursor.close()

    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if sqliteConnection:
            sqliteConnection.close()
            print("The SQLite connection is closed")

def save_abuse_ips(ip_list):
    tuple_ip = []
    for ip_data in ip_list:
        tuple_ip.append((ip_data["ipAddress"], ip_data["countryCode"], ip_data["abuseConfidenceScore"], ip_data["lastReportedAt"]))

    sqliteConnection = None

    try:
        sqliteConnection = sqlite3.connect(DB_PATH)
        abuse_insert_query = '''INSERT INTO abuseData (ip_address, country_code, abuse_score, last_reported_at)
                                VALUES (?, ?, ?, ?)
                                ON CONFLICT (ip_address) DO UPDATE SET
                                    country_code = excluded.country_code,
                                    abuse_score = excluded.abuse_score,
                                    last_reported_at = excluded.last_reported_at;'''

        cursor = sqliteConnection.cursor()
        print("Successfully connected to SQLite")
        cursor.executemany(abuse_insert_query, tuple_ip)
        sqliteConnection.commit()
        print("SQLite table updated")
        cursor.close()

    except sqlite3.Error as error:
            print("Error while connecting to SQLite:", error)
    finally:
        if sqliteConnection:
            sqliteConnection.close()
            print("The SQLite connection is closed")

def save_cloudflare_trends(trends_list):
    tuple_trends = []
    for trends in trends_list:
        tuple_trends.append((trends["origin_country_alpha2"], trends["origin_country_name"], trends["rank"], float(trends["value"])))

    sqliteConnection = None

    try:
        sqliteConnection = sqlite3.connect(DB_PATH)
        cloudflare_insert_query = '''INSERT INTO cloudflareData (country_code, country_name, rank, attack_share)
                                VALUES (?, ?, ?, ?)
                                ON CONFLICT (country_code) DO UPDATE SET
                                    country_name = excluded.country_name,
                                    rank = excluded.rank,
                                    attack_share = excluded.attack_share;'''

        cursor = sqliteConnection.cursor()
        print("Successfully connected to SQLite")
        cursor.executemany(cloudflare_insert_query, tuple_trends)
        sqliteConnection.commit()
        print("SQLite table updated")
        cursor.close()

    except sqlite3.Error as error:
            print("Error while connecting to SQLite:", error)
    finally:
        if sqliteConnection:
            sqliteConnection.close()
            print("The SQLite connection is closed")    

def get_abuse_ips(limit=10):
    sqliteConnection = None

    try:
        sqliteConnection = sqlite3.connect(DB_PATH)
        abuse_ips = '''SELECT ip_address, country_code, abuse_score, last_reported_at
                    FROM abuseData LIMIT ?;'''

        cursor = sqliteConnection.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(abuse_ips, (limit,))
        records = cursor.fetchall()
        print("Total rows are:", len(records))
        print("Printing each row")
        for row in records:
             print("ip address:", row[0])
             print("country code:", row[1])
             print("abuse score:", row[2])
             print("last reported at:", row[3])

        cursor.close()

    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if sqliteConnection:
            sqliteConnection.close()
            print("The SQLite connection is closed")

def get_cloudflare_trends():
    sqliteConnection = None
    
    try:
        sqliteConnection = sqlite3.connect(DB_PATH)
        cloudflare_trends = '''SELECT * FROM cloudflareData ORDER BY rank ASC'''
    
        cursor = sqliteConnection.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(cloudflare_trends)
        records = cursor.fetchall()
        print("Total rows are:", len(records))
        print("Printing each row")
        for row in records:
            print("country code:", row[0])
            print("country name:", row[1])
            print("rank:", row[2])
            print("attack share:", row[3])
    
        cursor.close()
    
    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if sqliteConnection:
            sqliteConnection.close()
            print("The SQLite connection is closed")

if __name__ == "__main__":
    init_db()

    with open("abuse_sample.json", "r") as f:
        abuse_sample = json.load(f)

    with open("cloudflare_sample.json", "r") as f:
        cloudflare_sample = json.load(f)
    
    save_abuse_ips(abuse_sample)
    save_cloudflare_trends(cloudflare_sample)

    get_abuse_ips()
    get_cloudflare_trends()