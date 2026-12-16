import requests
import os
import json
from cloudflare import Cloudflare
from dotenv import load_dotenv

load_dotenv()

API_KEY_ABUSE = os.getenv("ABUSE_API")
API_KEY_CLOUDFLARE = os.getenv("CLOUDFLARE_RADAR_API")

# Add Basic Error Guarding (For status code other than 200)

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

    print("Status Code:", abuseList.status_code)

    return abuseList.json()["data"]

def get_cloudflare_trends():
    client = Cloudflare(api_token=API_KEY_CLOUDFLARE)

    cF = client.radar.attacks.layer3.top.locations.origin(date_range="7d")

    return cF.top_0

if __name__ == "__main__":
    malicious_ips = get_abuse_ips()
    attack_trends = get_cloudflare_trends()

    # AbuseIPDB
    for item in malicious_ips:
        print("IpAddress:", item["ipAddress"], "\n","Abuse Confidence Score:",item["abuseConfidenceScore"], "\n")

    # CloudFlare
    for country in attack_trends:
        print(country.rank, country.origin_country_name, country.value)