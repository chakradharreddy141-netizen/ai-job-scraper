# Scrape Vibecoding Job Listings Workflow

This workflow automates the collection of entry-level jobs requiring AI-fluent building ("vibecoding") skills across major job sites in India.

## Step 1: Initialize Workspace & Credentials
- Verify that `Job_scraper/.env` contains the required `TAVILY_API_KEY` and `GEMINI_API_KEY`.
- Ensure output files will be written to the local folder.

## Step 2: Search Job Listings
- Execute `tools/scrape_jobs.py`.
- The script should target the following query variations:
  - `"vibecoding" OR "vibe coding" India`
  - `"Cursor AI" OR "Replit Agent" OR "Bolt.new" OR "v0.dev" developer India`
  - `AI-assisted developer junior India`
  - `"prompt engineer" entry level India`
  - `"AI Builder" junior India`
- Focus search results within:
  - Bangalore
  - Hyderabad
  - Chennai
  - Delhi/NCR
  - Pune
- Limit to entry-level roles (0-1 years experience).

## Step 3: Parse & De-duplicate
- The scraping script will load search content and feed it to the Gemini API to extract details.
- Required fields per job listing:
  - **Job Title**: The position name.
  - **Company**: The hiring organization.
  - **Location**: Preferred cities.
  - **Experience**: 0-1 years verification.
  - **Key Skills**: List of AI tools (Cursor, Claude, prompt engineering) and programming languages.
  - **Job Summary**: Brief 2-sentence description of the role.
  - **Apply Link**: Source URL of the listing.
- De-duplicate listings by company name and title.

## Step 4: Export to Excel
- Write the final de-duplicated listings into `Job_scraper/jobs_list.xlsx`.
- Style the spreadsheet with:
  - Styled headers.
  - Auto-fitted column widths.
  - Alternating row background colors for readability.
