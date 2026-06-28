import os
import requests
from dotenv import load_dotenv

load_dotenv()
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

def map_site(url):
    print(f"Mapping site: {url}")
    response = requests.post(
        "https://api.firecrawl.dev/v2/map",
        json={"url": url},
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
        }
    )
    if response.status_code == 200:
        data = response.json()
        print("Success! Links found:")
        links = data.get("links", [])
        print(f"Total links: {len(links)}")
        for l in links[:20]:
            print(l)
    else:
        print(f"Failed with status code {response.status_code}: {response.text}")

if __name__ == "__main__":
    map_site("https://jsremotely.com")
