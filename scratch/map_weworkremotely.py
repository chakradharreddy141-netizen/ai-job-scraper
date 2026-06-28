import os
import requests
from dotenv import load_dotenv

load_dotenv()
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

def map_site(url):
    print(f"Mapping site: {url}")
    response = requests.post(
        "https://api.firecrawl.dev/v2/map",
        json={"url": url, "limit": 1000},
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
        }
    )
    if response.status_code == 200:
        data = response.json()
        links = data.get("links", [])
        print(f"Total links found: {len(links)}")
        os.makedirs(".tmp", exist_ok=True)
        # Filter for job categories or listing urls
        categories = []
        jobs = []
        for item in links:
            url_str = item.get("url", "")
            if "/categories/" in url_str:
                categories.append(item)
            elif "/remote-jobs/" in url_str:
                jobs.append(item)
                
        print(f"Found {len(categories)} category links.")
        print(f"Found {len(jobs)} job links.")
        
        with open(".tmp/weworkremotely_links.json", "w") as f:
            json.dump({"categories": categories, "jobs": jobs, "all": links}, f, indent=2)
        print("Wrote links to .tmp/weworkremotely_links.json")
    else:
        print(f"Failed with status code {response.status_code}: {response.text}")

if __name__ == "__main__":
    import json
    map_site("https://weworkremotely.com")
