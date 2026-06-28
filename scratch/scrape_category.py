import os
import requests
from dotenv import load_dotenv

load_dotenv()
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

def scrape_category():
    url = "https://api.firecrawl.dev/v2/scrape"
    payload = {
        "url": "https://weworkremotely.com/categories/remote-back-end-programming-jobs",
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
        with open(".tmp/backend_jobs.md", "w", encoding="utf-8") as f:
            f.write(markdown)
        print("Success! Category jobs written to .tmp/backend_jobs.md")
    else:
        print(f"Failed with status code {response.status_code}: {response.text}")

if __name__ == "__main__":
    scrape_category()
