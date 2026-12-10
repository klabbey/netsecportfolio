import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PartnerIntelBot/1.0)"}

PARTNERS = [
    "Palo Alto Networks", "F5 Networks", "Check Point Software",
    "Fortinet", "Arista Networks", "Cisco",
    "CrowdStrike", "SentinelOne", "Zscaler", "Cloudflare"
]

INDUSTRY_FEEDS = [
    ("The Hacker News", "https://feeds.feedburner.com/TheHackersNews"),
    ("Bleeping Computer", "https://www.bleepingcomputer.com/feed/"),
    ("Dark Reading", "https://www.darkreading.com/rss.xml"),
    ("Network World", "https://www.networkworld.com/feed/"),
    ("CRN Security", "https://www.crn.com/news/security/rss.xml"),
    ("CRN Networking", "https://www.crn.com/news/networking/rss.xml"),
    ("Security Week", "https://www.securityweek.com/feed/"),
    ("SDX Central", "https://www.sdxcentral.com/sdx-en/rss/"),
    ("Silicon Angle", "https://siliconangle.com/feed/"),
    ("Helpnet Security", "https://www.helpnetsecurity.com/feed/"),
    ("CSO Online", "https://www.csoonline.com/feed/")
]

MA_QUERY = '(cybersecurity OR networking) AND (acquisition OR merger OR acquires OR acquired) when:14d'

def google_news_url(query):
    encoded = urllib.parse.quote(query)
    return f"https://news.google.com/rss/search?q={encoded}&hl=en-US&gl=US&ceid=US:en"

def fetch_rss(url, default_source="News", limit=5):
    items = []
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            root = ET.fromstring(resp.read())
        for item in root.findall(".//item")[:limit]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            source_el = item.find("source")
            source = source_el.text.strip() if source_el is not None and source_el.text else default_source
            if title and link:
                items.append({
                    "title": title,
                    "link": link,
                    "date": pub_date[:16],
                    "source": source
                })
    except Exception as e:
        print(f"Skipping {url}: {e}")
    return items

def main():
    ist = timezone(timedelta(hours=5, minutes=30))
    data = {
        "updated_at": datetime.now(ist).strftime("%d %b %Y, %I:%M %p IST"),
        "industry": [],
        "ma": fetch_rss(google_news_url(MA_QUERY), default_source="M&A Wire", limit=10),
        "partners": {}
    }

    for name, url in INDUSTRY_FEEDS:
        data["industry"].extend(fetch_rss(url, default_source=name, limit=3))

    for partner in PARTNERS:
        q = f'"{partner}" AND (security OR networking OR cloud OR partner OR earnings) when:7d'
        data["partners"][partner] = fetch_rss(google_news_url(q), default_source=partner, limit=4)

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("Updated data.json successfully.")

if __name__ == "__main__":
    main()
