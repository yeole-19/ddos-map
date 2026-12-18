import requests
import os
import json
from cloudflare import Cloudflare
from dotenv import load_dotenv
from database import init_db, save_abuse_ips, save_cloudflare_trends

load_dotenv()

API_KEY_ABUSE = os.getenv("ABUSE_API")
API_KEY_CLOUDFLARE = os.getenv("CLOUDFLARE_RADAR_API")


def get_abuse_ips():
    url = "https://api.abuseipdb.com/api/v2/blacklist"

    headers = {
        "Key" : API_KEY_ABUSE,
        "Accept" : "application/json"
    }

    params = {
        "confidenceMinimum" : "90"
    }

    abuseList = requests.get(url, headers=headers, params=params)
    abuseList.raise_for_status()

    print("Status Code:", abuseList.status_code)

    return abuseList.json()["data"]

def get_cloudflare_trends():
    client = Cloudflare(api_token=API_KEY_CLOUDFLARE)

    cF = client.radar.attacks.layer3.top.locations.origin(date_range="30d")

    return cF.top_0

if __name__ == "__main__":
    malicious_ips = get_abuse_ips()
    attack_trends = get_cloudflare_trends()

    # AbuseIPDB
    for item in malicious_ips[:10]:
        print("IpAddress:", item["ipAddress"], "\n","Abuse Confidence Score:",item["abuseConfidenceScore"], "\n")

    # Saving to JSON
    with open("abuse_sample.json", "w") as f:
        json.dump(malicious_ips, f, indent=4)

    # CloudFlare

    trends_list = []

    for country in attack_trends:
        print(country.rank, country.origin_country_name, country.value)
        # Saving to JSON
        trends_list.append(country.model_dump())

    with open("cloudflare_sample.json", "w") as f:
        json.dump(trends_list, f, indent=4)

    init_db()

    save_abuse_ips(malicious_ips)
    save_cloudflare_trends(trends_list)
