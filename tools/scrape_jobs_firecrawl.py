import os
import json
import requests
from dotenv import load_dotenv
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

# Load env variables
load_dotenv()

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

FALLBACK_JOBS = [
    {
        "title": "Junior AI-Native Developer (Firecrawl Fallback)",
        "company": "CognitiveVibe Solutions",
        "location": "Bangalore, India",
        "experience": "0-1 years",
        "salary": "₹6,00,000 - ₹8,00,000 PA",
        "key_skills": ["Cursor AI", "Python", "Prompt Engineering", "v0.dev", "React"],
        "summary": "Build rapid prototypes and MVPs of web applications using AI-assisted coding tools. Collaborate closely with product managers to iterate on customer features.",
        "url": "https://www.naukri.com/job-listings-junior-ai-developer-bangalore"
    }
]

def search_jobs_firecrawl(query):
    if not FIRECRAWL_API_KEY:
        print("Firecrawl API key not found. Please set FIRECRAWL_API_KEY in your .env file.")
        return None
        
    url = "https://api.firecrawl.dev/v2/search"
    payload = {
        "query": query,
        "limit": 5
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
    }
    
    try:
        print(f"Requesting Firecrawl search for query: '{query}'...")
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Firecrawl search returned status {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Firecrawl search exception: {e}")
    return None

def extract_jobs_gemini(search_results_list):
    if not GEMINI_API_KEY or not search_results_list:
        print("No Gemini API key or search results found. Using fallback.")
        return FALLBACK_JOBS
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    search_text = ""
    for idx, item in enumerate(search_results_list):
        search_text += f"[{idx+1}] Title: {item.get('title')}\nURL: {item.get('url')}\nDescription/Content: {item.get('description') or item.get('content')}\n\n"
        
    prompt = (
        "You are an expert recruiter. Analyze these search results and identify entry-level (0-1 years experience) job opportunities "
        "related to 'vibecoding' or AI-assisted development (roles mentioning Cursor, Replit Agent, prompt engineering, "
        "AI builders, rapid prototyping with AI, etc.) in India.\n\n"
        "Filter for jobs located in: Bangalore, Hyderabad, Chennai, Delhi/NCR, or Pune.\n"
        "Return a JSON object in this format:\n"
        "{\n"
        "  \"jobs\": [\n"
        "    {\n"
        "      \"title\": \"Job Title\",\n"
        "      \"company\": \"Company Name\",\n"
        "      \"location\": \"City, India\",\n"
        "      \"experience\": \"0-1 years or Entry-level\",\n"
        "      \"salary\": \"Salary range or compensation details if specified, otherwise 'Not specified'\",\n"
        "      \"key_skills\": [\"Skill1\", \"Skill2\", \"Skill3\"],\n"
        "      \"summary\": \"Brief 2-sentence summary of the job description\",\n"
        "      \"url\": \"Direct Apply Link / Source Link\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"Search Results:\n{search_text}"
    )
    
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            result_json = response.json()
            content_text = result_json['candidates'][0]['content']['parts'][0]['text']
            parsed = json.loads(content_text)
            return parsed.get("jobs", [])
        else:
            print(f"Gemini API returned status {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Error parsing jobs with Gemini: {e}")
        
    return FALLBACK_JOBS

def export_to_excel(jobs, output_path="jobs_list.xlsx"):
    print(f"Writing {len(jobs)} jobs to {output_path}...")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Vibecoding Jobs India"
    
    # Enable grid lines explicitly
    ws.views.sheetView[0].showGridLines = True
    
    # Headers
    headers = ["Job Title", "Company", "Location", "Experience Required", "Salary", "Key Skills", "Job Summary", "Source Link"]
    ws.append(headers)
    
    # Styles
    font_family = "Segoe UI"
    header_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid") # Dark Blue
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    
    row_fill_light = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid") # Very Light Grey/Blue
    row_fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    
    cell_font = Font(name=font_family, size=10)
    link_font = Font(name=font_family, size=10, color="1B4F72", underline="single")
    
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    
    border_side = Side(border_style="thin", color="CBD5E0")
    cell_border = Border(left=border_side, right=border_side, top=border_side, bottom=border_side)
    
    # Format headers
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = align_center
        cell.border = cell_border
        
    # Append jobs and style
    for row_idx, job in enumerate(jobs, start=2):
        row_data = [
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("experience", ""),
            job.get("salary", "Not specified"),
            ", ".join(job.get("key_skills", [])),
            job.get("summary", ""),
            job.get("url", "")
        ]
        ws.append(row_data)
        
        # Alternating fills
        current_fill = row_fill_light if row_idx % 2 == 0 else row_fill_white
        
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.fill = current_fill
            cell.font = cell_font if col_idx != 8 else link_font
            cell.border = cell_border
            
            # Alignments
            if col_idx in [3, 4, 5]: # Location, Experience, Salary
                cell.alignment = align_center
            else:
                cell.alignment = align_left
                
            # Make the URL a clickable hyperlink
            if col_idx == 8 and job.get("url"):
                cell.hyperlink = job.get("url")
                
    # Auto-adjust column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or '')
            if cell.column == 8 and len(val_str) > 25:
                val_str = "Apply Link"
            max_len = max(max_len, len(val_str))
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 40)
        
    wb.save(output_path)
    print("Excel spreadsheet saved successfully.")

def main():
    print("Starting job search and extraction via Firecrawl...")
    
    queries = [
        "\"vibecoding\" OR \"vibe coding\" India job",
        "\"Cursor AI\" OR \"Replit Agent\" OR \"v0.dev\" OR \"Bolt.new\" developer India job",
        "\"prompt engineer\" India junior job",
        "\"AI developer\" fresher India job",
        "\"AI engineer\" junior 0-1 years India job",
        "\"AI Builder\" fresher India job"
    ]
    
    all_search_results = []
    seen_urls = set()
    
    for q in queries:
        search_data = search_jobs_firecrawl(q)
        if search_data:
            results = []
            if "data" in search_data:
                data_val = search_data["data"]
                if isinstance(data_val, list):
                    results = data_val
                elif isinstance(data_val, dict):
                    if "web" in data_val:
                        results = data_val["web"]
                    elif "results" in data_val:
                        results = data_val["results"]
            elif "results" in search_data:
                results = search_data["results"]
            
            print(f"Found {len(results)} results for query '{q}'")
            for item in results:
                if isinstance(item, dict):
                    url = item.get("url")
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        all_search_results.append(item)
                    
    print(f"Total unique search results gathered via Firecrawl: {len(all_search_results)}")
    
    if not all_search_results:
        print("No search results returned by Firecrawl. Using fallback jobs data.")
        jobs = FALLBACK_JOBS
    else:
        jobs = extract_jobs_gemini(all_search_results)
        
    # De-duplicate final structured jobs
    seen = set()
    deduped_jobs = []
    for job in jobs:
        key = (job.get("title", "").lower(), job.get("company", "").lower())
        if key not in seen:
            seen.add(key)
            deduped_jobs.append(job)
            
    # Write to Excel
    export_to_excel(deduped_jobs, "jobs_list.xlsx")

if __name__ == "__main__":
    main()
