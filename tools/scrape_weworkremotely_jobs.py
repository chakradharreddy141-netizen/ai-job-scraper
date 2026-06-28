import os
import re
import requests
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from dotenv import load_dotenv

# Load env variables
load_dotenv()

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

CATEGORIES = [
    "remote-back-end-programming-jobs",
    "remote-front-end-programming-jobs",
    "remote-full-stack-programming-jobs",
    "remote-sales-and-marketing-jobs",
    "remote-design-jobs",
    "remote-customer-support-jobs",
    "remote-product-jobs",
    "remote-devops-sysadmin-jobs",
    "remote-management-and-finance-jobs",
    "all-other-remote-jobs"
]

def scrape_category_markdown(category_name):
    url = "https://api.firecrawl.dev/v2/scrape"
    target_url = f"https://weworkremotely.com/categories/{category_name}"
    payload = {
        "url": target_url,
        "formats": ["markdown"]
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}"
    }
    
    print(f"Scraping category '{category_name}' from WeWorkRemotely...")
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            data = response.json()
            return data.get("data", {}).get("markdown", "")
        else:
            print(f"Failed to scrape {category_name}. Status: {response.status_code}")
    except Exception as e:
        print(f"Exception scraping {category_name}: {e}")
    return ""

def parse_jobs_from_markdown(markdown_content, category_name):
    # Regex to extract links to remote-jobs
    # Format: [**Title**\n...\n...](https://weworkremotely.com/remote-jobs/url)
    pattern = r'\[\*\*([^*]+)\*\*(.*?)]\((https://weworkremotely.com/remote-jobs/[^)]+)\)'
    matches = re.findall(pattern, markdown_content, re.DOTALL)
    
    parsed_jobs = []
    for title_raw, inner_text, url in matches:
        title = title_raw.strip()
        url = url.strip()
        
        # Parse inner lines
        lines = [line.strip() for line in inner_text.replace('\\', '\n').split('\n') if line.strip()]
        
        company = "Unknown"
        location_parts = []
        salary = "Not specified"
        job_type = "Full-Time" # Default fallback
        
        # Remove markdown images from lines
        cleaned_lines = []
        for line in lines:
            cleaned = re.sub(r'!\[.*?]\(.*?\)', '', line).strip()
            if cleaned:
                cleaned_lines.append(cleaned)
                
        # Parse based on structure
        if len(cleaned_lines) >= 2:
            # First line is date/new metadata, second line is company name
            company = cleaned_lines[1]
            
            for line in cleaned_lines[2:]:
                # Check if it represents salary
                if '$' in line or 'USD' in line or 'CAD' in line or 'EUR' in line or '£' in line:
                    salary = line
                # Check if it represents job type
                elif line in ["Full-Time", "Contract", "Part-Time", "Internship", "Intern"]:
                    job_type = line
                # Skip metadata
                elif line in ["Featured", "Top 100", "New"]:
                    continue
                # Otherwise treat as location/region
                else:
                    location_parts.append(line)
                    
        location = ", ".join(location_parts) if location_parts else "Anywhere in the World"
        
        parsed_jobs.append({
            "title": title,
            "company": company,
            "location": location,
            "experience": "Entry-level / Mid / Senior", # WeWorkRemotely does not list exp directly
            "salary": salary,
            "key_skills": category_name.replace("remote-", "").replace("-jobs", "").replace("-", " ").title(),
            "summary": f"Fully remote role in {company} categorized under {category_name.replace('remote-', '').replace('-jobs', '').replace('-', ' ').title()}.",
            "url": url
        })
        
    return parsed_jobs

def export_to_excel(jobs, output_path="jobs_list.xlsx"):
    print(f"Writing {len(jobs)} jobs to {output_path}...")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "WeWorkRemotely Jobs"
    
    # Enable grid lines explicitly
    ws.views.sheetView[0].showGridLines = True
    
    # Headers
    headers = ["Job Title", "Company", "Location", "Category/Skills", "Salary", "Job Type", "Job Summary", "Source Link"]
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
            job.get("key_skills", ""),
            job.get("salary", "Not specified"),
            job.get("experience", "Full-Time"), # Map experience field which stores Type/Experience
            job.get("summary", ""),
            job.get("url", "")
        ]
        
        # Adjust experience to represent actual parsed job type if possible
        # Let's write the parsed job type value
        row_data[5] = job.get("job_type", "Full-Time")
        
        ws.append(row_data)
        
        # Alternating fills
        current_fill = row_fill_light if row_idx % 2 == 0 else row_fill_white
        
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.fill = current_fill
            cell.font = cell_font if col_idx != 8 else link_font
            cell.border = cell_border
            
            # Alignments
            if col_idx in [3, 4, 5, 6]: # Location, Category, Salary, Job Type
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
    print("Starting site-wide crawl on WeWorkRemotely using Firecrawl...")
    
    all_jobs = []
    seen_keys = set()
    
    for category in CATEGORIES:
        markdown = scrape_category_markdown(category)
        if not markdown:
            continue
            
        jobs = parse_jobs_from_markdown(markdown, category)
        print(f"Parsed {len(jobs)} jobs from category '{category}'")
        
        for job in jobs:
            # Fix job type assignment
            # In parse_jobs_from_markdown, we saved it in 'job_type' key
            # Let's ensure it maps correctly to the dict
            job["job_type"] = job.get("job_type", "Full-Time")
            
            key = (job["title"].lower(), job["company"].lower())
            if key not in seen_keys:
                seen_keys.add(key)
                all_jobs.append(job)
                
    print(f"Total unique job listings scraped: {len(all_jobs)}")
    
    if all_jobs:
        # Export all found listings to Excel
        export_to_excel(all_jobs, "jobs_list.xlsx")
    else:
        print("No job listings scraped. Spreadsheet not generated.")

if __name__ == "__main__":
    main()
