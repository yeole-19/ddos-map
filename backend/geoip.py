import geoip2.database
import geoip2.errors
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent/"ddos_data.db"
GEOIP_PATH = Path(__file__).resolve().parent/"GeoLite2-City.mmdb"

def get_coordinates(ip_address, reader):
    try:
        response = reader.city(ip_address)
        lat = response.location.latitude
        lon = response.location.longitude
        city = response.city.name
        return (lat, lon, city, ip_address)
    except geoip2.errors.AddressNotFoundError:
        return (None, None, None, ip_address)

def enrich_abuse_ips():
    connect = None
    try:
        connect = sqlite3.connect(DB_PATH)
        enrich_query = '''UPDATE abuseData
                        SET latitude = ?, longitude = ?, city = ?
                        WHERE ip_address = ?;'''

        get_ip_query = '''SELECT ip_address FROM abuseData
                        WHERE latitude IS NULL OR longitude IS NULL;'''

        cursor = connect.cursor()
        print("Successfully connected to SQLite")
        cursor.execute(get_ip_query)
        rows = cursor.fetchall()
        updates = []
        with geoip2.database.Reader(GEOIP_PATH) as reader:
            for row in rows:
                updates.append(get_coordinates(row[0], reader))
        cursor.executemany(enrich_query, updates)
        connect.commit()
        print("SQLite table updated")
        cursor.close()

    except sqlite3.Error as error:
        print("Error while connecting to SQLite:", error)
    finally:
        if connect:
            connect.close()
            print("The SQLITE connection is closed.")

if __name__ == '__main__':
    enrich_abuse_ips()