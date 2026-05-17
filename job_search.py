import os
import requests
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv("/home/mizan/job-alert-bot/.env")

BRAVE_API_KEY = os.getenv("BRAVE_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

TRUSTED_DOMAINS = [
    "myworkdayjobs.com",
    "greenhouse.io",
    "lever.co",
    "jobs.toronto.ca",
    "careers.cgi.com",
    "jobs.rogers.com",
    "td.com",
    "uhn.ca",
    "linkedin.com/jobs",
    "indeed.com",
    "jobbank.gc.ca",
    "workopolis.com",
    "glassdoor.ca",
    "monster.ca"
]

queries = [
    "IT Support Technician Toronto jobs",
    "Help Desk Technician Toronto jobs",
    "Service Desk Analyst Toronto jobs",
    "Desktop Support Analyst Toronto jobs",
    "Technical Support Specialist Toronto jobs",
    "Junior IT Analyst Toronto jobs",
    "Junior Systems Administrator Toronto jobs",
    "Network Administrator Toronto jobs",
    "Application Support Analyst Toronto jobs",
    "SOC Analyst Toronto jobs",
    "Cybersecurity Analyst Toronto jobs",
    "Information Security Analyst Toronto jobs",
    "IT Support Scarborough jobs",
    "Service Desk Analyst GTA jobs",
    "IT Support site:myworkdayjobs.com Toronto",
    "IT Support site:greenhouse.io Toronto",
    "IT Support site:lever.co Toronto",
    "Service Desk site:jobs.toronto.ca Toronto",
    "IT Support site:jobbank.gc.ca Toronto"
]

def trusted_domain(url):
    parsed = urlparse(url)
    full = f"{parsed.netloc}{parsed.path}".lower()
    return any(domain in full for domain in TRUSTED_DOMAINS)

def brave_search(query):
    url = "https://api.search.brave.com/res/v1/web/search"

    headers = {
        "Accept": "application/json",
        "X-Subscription-Token": BRAVE_API_KEY
    }

    params = {
        "q": query,
        "count": 5,
        "country": "ca",
        "search_lang": "en"
    }

    response = requests.get(url, headers=headers, params=params, timeout=20)

    if response.status_code != 200:
        print("Brave API error:", response.status_code, response.text)
        return []

    return response.json().get("web", {}).get("results", [])

def link_works(url):
    try:
        response = requests.get(
            url,
            timeout=15,
            allow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        final_url = response.url.lower()

        bad_signs = [
            "404",
            "not-found",
            "page-not-found",
            "error",
            "expired",
            "removed",
            "notfound"
        ]

        if response.status_code >= 400:
            return False

        if any(bad in final_url for bad in bad_signs):
            return False

        return True

    except Exception:
        return False

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "disable_web_page_preview": True
    }

    response = requests.post(url, data=data, timeout=20)

    if response.status_code != 200:
        print("Telegram error:", response.status_code, response.text)

def main():
    if not BRAVE_API_KEY:
        print("Missing BRAVE_API_KEY in .env")
        return

    if not TELEGRAM_BOT_TOKEN:
        print("Missing TELEGRAM_BOT_TOKEN in .env")
        return

    if not TELEGRAM_CHAT_ID:
        print("Missing TELEGRAM_CHAT_ID in .env")
        return

    seen = set()
    results = []

    for query in queries:
        for item in brave_search(query):
            title = item.get("title", "No title")
            link = item.get("url", "")
            desc = item.get("description", "")

            if not link or link in seen:
                continue

            seen.add(link)

            if trusted_domain(link) and link_works(link):
                results.append((title, link, desc))

            if len(results) >= 10:
                break

        if len(results) >= 10:
            break

    if not results:
        send_telegram("No verified job links found this time.")
        return

    message = "Verified job links from Brave Search API:\n\n"

    for i, (title, link, desc) in enumerate(results, 1):
        message += f"{i}. {title}\n{link}\n{desc[:180]}\n\n"

    send_telegram(message[:3900])

if __name__ == "__main__":
    main()
