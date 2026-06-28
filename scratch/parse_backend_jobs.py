import re
import os

def test_parse():
    file_path = ".tmp/backend_jobs.md"
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return
        
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Regex to find links to remote-jobs
    # Format: [**Title**\n...\n...](https://weworkremotely.com/remote-jobs/url)
    pattern = r'\[\*\*([^*]+)\*\*(.*?)]\((https://weworkremotely.com/remote-jobs/[^)]+)\)'
    
    matches = re.findall(pattern, content, re.DOTALL)
    print(f"Total regex matches: {len(matches)}")
    
    for idx, (title, inner_text, url) in enumerate(matches[:5]):
        print(f"\n--- Match {idx+1} ---")
        print(f"Title: {title.strip()}")
        print(f"URL: {url.strip()}")
        
        # Parse inner text lines
        lines = [line.strip() for line in inner_text.replace('\\', '\n').split('\n') if line.strip()]
        print("Inner text lines:")
        for line in lines:
            # Clean markdown images
            clean_line = re.sub(r'!\[.*?]\(.*?\)', '', line).strip()
            if clean_line:
                print(f"  - {clean_line}")

if __name__ == "__main__":
    test_parse()
