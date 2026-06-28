# AI Developer Job Scraper

An automated job search and intelligence crawler designed to scrape, clean, de-duplicate, and analyze entry-level developer and AI-related job openings in India. The application outputs processed data directly to a clean Microsoft Excel database spreadsheet (`jobs_list.xlsx`).

## Core Capabilities

- **Smart Crawler Engine:** Automates searching and scraping job listings matching entry-level developer and AI-related positions (Python, LLMs, Machine Learning).
- **Data De-Duplication & Cleaning:** Compiles, cleans, and structures raw search outputs, eliminating redundant or stale postings.
- **Excel Database Compiler:** Automatically writes processed job parameters (Title, Company, Location, Experience, Salary, Skills, Summary, Link) into `jobs_list.xlsx`.
- **Integrated Analytics:** Features a statistical analysis module (`analyze_jobs.py`) that parses the Excel database and outputs job location distributions, top in-demand skills, and active hiring organizations.

---

## Directory Structure

```
Job_Scraper/
├── tools/
│   ├── scrape_jobs.py       # Main web crawler script
│   └── analyze_jobs.py      # Statistical parsing utility
├── workflows/
│   └── job_search_SOP.md    # Standard Operating Procedures for runs
├── jobs_list.xlsx           # Generated job database spreadsheet
├── .gitignore               # Ignored local files list
├── .env                     # API Secrets (ignored by git)
└── README.md                # System documentation
```

---

## Getting Started

### 1. Set Up Environment Variables
Create a local `.env` file in the project root:
```env
TAVILY_API_KEY=your_tavily_api_key
FIRECRAWL_API_KEY=your_firecrawl_api_key
```

### 2. Configure Python Virtual Environment
Install required python dependencies (e.g. `openpyxl`, `pandas`, `requests`):
```bash
pip install openpyxl pandas requests
```

### 3. Run Job Scraper
Trigger the web crawling process to query job boards and compile results:
```bash
python tools/scrape_jobs.py
```
This will fetch job search listings and write/update the database spreadsheet `jobs_list.xlsx`.

### 4. Run Job Analytics
Generate a localized job market summary report based on the database:
```bash
python tools/analyze_jobs.py
```
The script will compute statistical distributions and write a report at `test_results/job_analysis_report.md`.
