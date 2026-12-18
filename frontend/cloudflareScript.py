import pandas as pd
from dotenv import load_dotenv
import os
from cloudflare import Cloudflare
import json

load_dotenv()

API_KEY = os.getenv("CLOUDFLARE_RADAR_API")

client = Cloudflare(api_token=API_KEY,)

response = client.radar.attacks.layer3.top.locations.origin(date_range="3d")

with open("cloudflare_sample.json", "w") as f:
    cloudflare = json.load(f)

for country in response.top_0:
    print(country.rank, country.origin_country_name, country.value)