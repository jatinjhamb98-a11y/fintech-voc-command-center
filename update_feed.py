import os, json, requests
from datetime import datetime

APIFY_TOKEN = os.environ["APIFY_TOKEN"]
GEMINI_KEY = os.environ["GEMINI_API_KEY"]

APPS = {
    "CRED": "com.dreamplug.androidapp",
    "Jupiter": "money.jupiter",
    "Navi": "com.naviapp",
    "Slice": "indwin.c3.shareapp",
    "Fi": "com.epifi.paisa"
}

def fetch_playstore_data(app_id):
    # Calls Apify's official Google Play Scraper synchronously for latest 25 reviews + metadata
    url = f"https://api.apify.com/v2/acts/apify~google-play-scraper/run-sync-get-dataset-items?token={APIFY_TOKEN}"
    payload = {
        "startUrls": [{"url": f"https://play.google.com/store/apps/details?id={app_id}&hl=en_IN"}],
        "maxItems": 25,
        "sort": "NEWEST"
    }
    res = requests.post(url, json=payload, timeout=120)
    return res.json() if res.ok else []

def summarize_with_gemini(app_name, raw_items):
    snippets = [f"{r.get('score')}★: {r.get('text', '')[:180]}" for r in raw_items[:20] if r.get("text")]
    prompt = f"""
    Analyze these recent Google Play Store reviews for {app_name} (Indian fintech):
    {chr(10).join(snippets)}
    
    Return ONLY valid JSON with keys:
    "topFriction" (short 4-5 word phrase),
    "negShare" (e.g. "21.4%"),
    "vocQuote" (1 realistic composite user quote summarizing the #1 complaint),
    "unresolvedGap" (1 sentence comparing product updates vs user complaints).
    """
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=60)
    text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
    clean = text.replace("```json", "").replace("```", "").strip()
    return json.loads(clean)

def main():
    # Load existing feed to preserve static UI mockups & baseline fields
    with open("fintech_feed.json", "r") as f:
        feed = json.load(f)

    feed["lastUpdated"] = datetime.utcnow().strftime("%b %d, %Y (Auto-Synced)")

    for app in feed["apps"]:
        app_id = APPS.get(app["name"])
        if not app_id:
            continue
        items = fetch_playstore_data(app_id)
        if items:
            ai_summary = summarize_with_gemini(app["name"], items)
            app["topFriction"] = ai_summary.get("topFriction", app["topFriction"])
            app["negShare"] = ai_summary.get("negShare", app["negShare"])
            app["vocQuote"] = ai_summary.get("vocQuote", app["vocQuote"])
            app["unresolvedGap"] = ai_summary.get("unresolvedGap", app["unresolvedGap"])

    with open("fintech_feed.json", "w") as f:
        json.dump(feed, f, indent=2)

def fetch_youtube_indian_data(app_name):
    query = f"{app_name} bank OR credit card OR app review India"
    url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&q={query}&regionCode=IN&type=video&order=viewCount&maxResults=3&key={GEMINI_KEY}"
    res = requests.get(url, timeout=30).json()
    items = res.get("items", [])
    if not items:
        return None
    top_titles = [f"'{i['snippet']['title']}' ({i['snippet']['channelTitle']})" for i in items[:2]]
    return f"Top India YouTube videos: {', '.join(top_titles)}"

if __name__ == "__main__":
    main(if "creditCards" in feed:
        feed["creditCards"] = def refresh_credit_cards_with_gemini(current_cards):
    queries = [
        "new co-branded credit card launched India 2026",
        "best credit card India rewards cashback fee waiver 2026",
        "credit card devaluation reward cap change India 2026"
    ]
    headlines = []
    for q in queries:
        headlines.extend(fetch_fintech_news(q))

    prompt = f"""
    You are a Principal Fintech & Credit Card Product Manager in India (current date: December 2026).
    Review these recent Indian credit card launch & devaluation headlines:
    {chr(10).join(set(headlines))}

    Current dashboard JSON for creditCards:
    {json.dumps(current_cards)}

    Task:
    1. Automatically discover any major newly launched or top-performing Indian bank/fintech credit cards (e.g., Eternal SBI Credit Card, MakeMyTrip ICICI Card, HDFC Infinia, Axis Atlas, HSBC TravelOne, HSBC Live+, SBI Cashback, Federal Scapia, Axis SuperMoney RuPay, Tata Neu Infinity, Federal Paisaback).
    2. Ensure all 5 categories ("overall", "travel", "food", "grocery", "ecommerce") contain the true Top 5 cards ranked 1 to 5 based on current 2026 reward rates, monthly caps, and fee-waiver economics.
    3. Update any changed fees, caps, or newly launched cards automatically while strictly preserving the exact JSON schema ("rank", "name", "issuer", "type", "cardGradient", "annualFee", "waiverSpend", "headlineRate", "usp", "whenToGet", "metrics").
    4. Return ONLY valid JSON.
    """
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_KEY}"
    res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=90)
    if res.ok:
        text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
        clean = text.replace("```json", "").replace("```", "").strip()
        try:
            return json.loads(clean)
        except Exception:
            return current_cards
    return current_cards(feed["creditCards"]))
