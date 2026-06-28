import os
import requests
from dotenv import load_dotenv

load_dotenv()
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

def scrape_homepage():
    print("Scraping WeWorkRemotely homepage to understand structure...")
    url = "https://api.firecrawl.dev/v2/scrape"
    payload = {
        "url": "https://weworkremotely.com/",
        "formats": ["markdown"]
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        markdown = data.get("data", {}).get("markdown", "")
        os.makedirs(".tmp", exist_ok=True)
        with open(".tmp/weworkremotely_structure.md", "w", encoding="utf-8") as f:
            f.write(markdown)
        print("Success! Hompage structure written to .tmp/weworkremotely_structure.md")
    else:
        print(f"Failed with status code {response.status_code}: {response.text}")

if __name__ == "__main__":
    scrape_homepage()
