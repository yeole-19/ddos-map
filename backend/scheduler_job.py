from endpoint import get_abuse_ips, get_cloudflare_trends
from database import save_abuse_ips, save_cloudflare_trends
from geoip import enrich_abuse_ips
from datetime import datetime

def refresh_threat_data():
    print(f"[Scheduler] Starting threat data refresh at {datetime.now()}")
    # Make separate try catch block for both abuseIPDB and cloudFlare
    try:
        abuseData = get_abuse_ips()
        cloudflareData = get_cloudflare_trends()
        trends_list = [country.model_dump() for country in cloudflareData]

        save_abuse_ips(abuseData)
        save_cloudflare_trends(trends_list)
        enrich_abuse_ips()

        print(f"[Scheduler] Refresh complete at {datetime.now()}")
        
    except Exception as e:
        print(f"[Scheduler] Refresh failed: {e}")