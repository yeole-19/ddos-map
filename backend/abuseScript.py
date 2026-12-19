import requests
import os
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ABUSE_API")

url = "https://api.abuseipdb.com/api/v2/blacklist"

headers = {
    "Key" : API_KEY,
    "Accept" : "application/json"
}

params = {
    "confidenceMinimum" : "90"
}

# abuseList = requests.get(url, headers=headers, params=params)
with open("blacklist_sample.json", "r") as f:
    abuseList = json.load(f)

# print("Status Code:", abuseList.status_code)
# print(abuseList.json())

# with open("blacklist_sample.json", "w") as f:
#     json.dump(abuseList.json(), f)

# print(json.dumps(abuseList.json(), sort_keys=True, indent=4))

for item in abuseList["data"]:
    print("IpAddress:", item["ipAddress"], "\n","Abuse Confidence Score:",item["abuseConfidenceScore"], "\n")