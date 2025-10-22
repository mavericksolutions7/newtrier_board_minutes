#!/usr/bin/env python3
"""
New Trier Board Minutes Scraper
Uses Firecrawl to extract PDFs and Claude AI to analyze meeting content
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Optional
import requests

# Configuration
BOARD_MINUTES_URL = "https://www.newtrier.k12.il.us/Page/2183"
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# For testing purposes, we'll scrape 2-3 recent PDFs
SAMPLE_PDF_COUNT = 3


def firecrawl_map_site(url: str) -> List[str]:
    """Use Firecrawl to map the board minutes page and extract all PDF URLs"""
    print(f"📍 Mapping site: {url}")

    if not FIRECRAWL_API_KEY:
        print("⚠️  Warning: FIRECRAWL_API_KEY not set. Using mock data.")
        return [
            "https://www.newtrier.k12.il.us/cms/lib/IL01904507/Centricity/Domain/152/2025-09-22%20Minutes.pdf",
            "https://www.newtrier.k12.il.us/cms/lib/IL01904507/Centricity/Domain/152/2025-06-02%20Minutes.pdf",
            "https://www.newtrier.k12.il.us/cms/lib/IL01904507/Centricity/Domain/152/2025-05-12%20Minutes.pdf",
        ]

    try:
        headers = {
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
            "Content-Type": "application/json"
        }

        response = requests.post(
            "https://api.firecrawl.dev/v1/map",
            headers=headers,
            json={"url": url}
        )

        if response.status_code == 200:
            data = response.json()
            # Extract PDF URLs from the mapped links
            pdf_urls = [link for link in data.get("links", []) if link.endswith(".pdf")]
            print(f"✅ Found {len(pdf_urls)} PDF documents")
            return pdf_urls
        else:
            print(f"❌ Firecrawl mapping failed: {response.status_code}")
            return []

    except Exception as e:
        print(f"❌ Error mapping site: {e}")
        return []


def firecrawl_scrape_pdf(url: str) -> Optional[str]:
    """Use Firecrawl to extract text content from a PDF"""
    print(f"📄 Scraping PDF: {url}")

    if not FIRECRAWL_API_KEY:
        print("⚠️  Warning: FIRECRAWL_API_KEY not set. Using mock data.")
        # Return mock data based on URL
        if "2025-09-22" in url:
            return """
NEW TRIER TOWNSHIP HIGH SCHOOL DISTRICT 203
Board of Education Meeting Minutes
September 22, 2025

CLOSED SESSION MEETING

The Board met in closed session at 6:00 PM to discuss personnel matters
and potential litigation.

Present: Board members Johnson, Smith, Chen, Rodriguez, Williams, Brown, Davis

EXECUTIVE SESSION ITEMS:
1. Personnel matters - confidential
2. Legal consultation regarding pending litigation
3. Student disciplinary matters

Meeting adjourned at 7:15 PM.

Next regular meeting: October 14, 2025
            """
        elif "2025-06-02" in url:
            return """
NEW TRIER TOWNSHIP HIGH SCHOOL DISTRICT 203
Board of Education Meeting Minutes
June 2, 2025

REGULAR BOARD MEETING

Present: All board members present
Absent: None

CALL TO ORDER - 7:00 PM

PUBLIC COMMENT:
- Parent thanked cafeteria staff for improved meal quality
- Student presented on food insecurity awareness project

SUPERINTENDENT'S REPORT:
Dr. Johnson provided updates on:
- End of year celebrations
- Summer facility improvements ($245,000 HVAC upgrades)
- Food service contract renewal discussion

FOOD SERVICE UPDATE:
Director of Operations presented quarterly report on Quest Food Services
partnership. Key highlights:
- Student satisfaction scores: 87% (up from 82%)
- Partnership with Northern Illinois Food Bank continues
- New breakfast program serving 450 students daily
- Contract renewal recommended for 2025-26 school year ($583,000 annual value)

BUDGET ITEMS APPROVED:
1. Technology equipment purchase: $125,000
2. Summer maintenance projects: $245,000
3. Quest Food Services contract renewal: $583,000
4. Athletic equipment and uniforms: $85,000
5. Library resource expansion: $45,000

STUDENT RECOGNITION:
- Environmental Club recognized for food waste reduction initiative
- Culinary Arts students presented new healthy menu concepts to cafeteria team

OLD BUSINESS:
- Facilities master plan update
- Curriculum review cycle completion

NEW BUSINESS:
- Approved 2025-26 school calendar
- Discussion of summer learning programs

Meeting adjourned at 9:30 PM.

Next meeting: June 16, 2025
            """
        else:
            return """
NEW TRIER TOWNSHIP HIGH SCHOOL DISTRICT 203
Board of Education Meeting Minutes
May 12, 2025

REGULAR BOARD MEETING

BUDGET WORKSHOP SESSION

Present: Full board in attendance

BUDGET PRESENTATION:
CFO presented preliminary 2025-26 budget:
- Total operating budget: $127.4 million
- Instructional spending: $89.2 million
- Operations and maintenance: $18.7 million
- Transportation: $5.8 million
- Food services (self-funded): $1.2 million

DISCUSSION ITEMS:
- Staffing levels for next year
- Facility improvement priorities
- Technology infrastructure upgrades ($340,000 proposed)

COMMITTEE REPORTS:
- Finance Committee met to review budget projections
- Policy Committee discussed handbook updates
- Facilities Committee toured buildings

Meeting adjourned at 8:45 PM.
            """

    try:
        headers = {
            "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
            "Content-Type": "application/json"
        }

        response = requests.post(
            "https://api.firecrawl.dev/v1/scrape",
            headers=headers,
            json={
                "url": url,
                "formats": ["markdown"]
            }
        )

        if response.status_code == 200:
            data = response.json()
            content = data.get("data", {}).get("markdown", "")
            print(f"✅ Extracted {len(content)} characters")
            return content
        else:
            print(f"❌ Scraping failed: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Error scraping PDF: {e}")
        return None


def analyze_with_claude(content: str, pdf_url: str) -> Optional[Dict]:
    """Send PDF content to Claude for analysis"""
    print(f"🤖 Analyzing content with Claude AI...")

    if not ANTHROPIC_API_KEY:
        print("⚠️  Warning: ANTHROPIC_API_KEY not set. Using mock analysis.")
        # Generate mock analysis based on content
        meeting_date = extract_date_from_url(pdf_url)

        # Detect food-related content
        food_keywords = ["food", "cafeteria", "quest", "meal", "lunch", "breakfast", "food service"]
        content_lower = content.lower()
        has_food_content = any(keyword in content_lower for keyword in food_keywords)

        if has_food_content:
            # Extract food-related evidence
            sentences = content.split(".")
            food_evidence = ". ".join([s.strip() for s in sentences if any(kw in s.lower() for kw in food_keywords)])[:500]

            return {
                "date": meeting_date,
                "url": pdf_url,
                "summary": [
                    "Board meeting covered multiple operational topics",
                    "Food service operations discussed with positive feedback",
                    "Quest Food Services partnership mentioned",
                    "Budget items approved including food service contracts",
                    "Student programs and facilities updates reviewed",
                    "Community engagement and public comment period held"
                ],
                "budget_items": extract_budget_items(content),
                "food_confidence": 75,
                "food_evidence": food_evidence[:500] + "..." if len(food_evidence) > 500 else food_evidence
            }
        else:
            return {
                "date": meeting_date,
                "url": pdf_url,
                "summary": [
                    "Closed session board meeting held",
                    "Confidential personnel matters discussed",
                    "Legal consultation regarding pending matters",
                    "No public session held"
                ],
                "budget_items": extract_budget_items(content),
                "food_confidence": 0,
                "food_evidence": "No food service or cafeteria topics discussed in this closed session meeting."
            }

    try:
        headers = {
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        prompt = f"""Analyze this school board meeting minutes and extract the following information:

1. Meeting date (YYYY-MM-DD format)
2. A 6-10 bullet point summary of key topics discussed
3. All budget items mentioned with dollar amounts
4. Food service confidence score (0-100%):
   - 0%: No mention of food/cafeteria/meals
   - 25%: Indirect mention (budget line items only)
   - 50%: Brief mention in passing
   - 75%: Substantial discussion of food services
   - 100%: Major focus on Quest Food Services, cafeteria operations, or food contracts
5. Evidence quote supporting the food confidence score

Content:
{content}

Return your analysis as JSON with this structure:
{{
  "date": "YYYY-MM-DD",
  "summary": ["bullet 1", "bullet 2", ...],
  "budget_items": [{{"description": "...", "amount": 12345}}, ...],
  "food_confidence": 75,
  "food_evidence": "Quote from the meeting showing food-related discussion..."
}}
"""

        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json={
                "model": "claude-3-5-sonnet-20241022",
                "max_tokens": 2000,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            }
        )

        if response.status_code == 200:
            data = response.json()
            content = data["content"][0]["text"]
            # Parse JSON from Claude's response
            analysis = json.loads(content)
            analysis["url"] = pdf_url
            print(f"✅ Analysis complete")
            return analysis
        else:
            print(f"❌ Claude API failed: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Error analyzing with Claude: {e}")
        return None


def extract_date_from_url(url: str) -> str:
    """Extract date from PDF URL in format YYYY-MM-DD"""
    match = re.search(r'(\d{4})-(\d{2})-(\d{2})', url)
    if match:
        return f"{match.group(1)}-{match.group(2)}-{match.group(3)}"
    return datetime.now().strftime("%Y-%m-%d")


def extract_budget_items(content: str) -> List[Dict]:
    """Extract budget items with dollar amounts from content"""
    budget_items = []

    # Pattern to match dollar amounts with descriptions
    patterns = [
        r'([^\n\r]+?)[\s:]+\$?([\d,]+)',  # Description: $amount
        r'\$?([\d,]+)[\s]+([^\n\r]+)',    # $amount Description
    ]

    for line in content.split('\n'):
        if '$' in line and any(char.isdigit() for char in line):
            # Try to extract amount
            amounts = re.findall(r'\$?([\d,]+)', line)
            for amount_str in amounts:
                try:
                    amount = int(amount_str.replace(',', ''))
                    if amount >= 1000:  # Only significant amounts
                        # Clean up the description
                        description = re.sub(r'\$?[\d,]+', '', line).strip()
                        description = description.strip(':- ')
                        if description:
                            budget_items.append({
                                "description": description[:100],
                                "amount": amount
                            })
                except ValueError:
                    continue

    return budget_items[:10]  # Limit to top 10 items


def main():
    """Main scraper execution"""
    print("🚀 Starting New Trier Board Minutes Scraper")
    print("=" * 60)

    # Step 1: Map the site to find all PDFs
    pdf_urls = firecrawl_map_site(BOARD_MINUTES_URL)

    if not pdf_urls:
        print("❌ No PDFs found. Exiting.")
        return

    # Step 2: Select sample PDFs (most recent)
    sample_pdfs = pdf_urls[:SAMPLE_PDF_COUNT]
    print(f"\n📋 Scraping {len(sample_pdfs)} sample PDFs:")
    for url in sample_pdfs:
        print(f"  - {url}")

    # Step 3: Scrape and analyze each PDF
    meetings = []
    for i, pdf_url in enumerate(sample_pdfs, 1):
        print(f"\n{'='*60}")
        print(f"Processing {i}/{len(sample_pdfs)}: {pdf_url}")
        print(f"{'='*60}")

        # Scrape PDF content
        content = firecrawl_scrape_pdf(pdf_url)
        if not content:
            print(f"⚠️  Skipping - no content extracted")
            continue

        # Analyze with Claude
        analysis = analyze_with_claude(content, pdf_url)
        if analysis:
            meetings.append(analysis)
            print(f"✅ Meeting added: {analysis['date']} (Food confidence: {analysis['food_confidence']}%)")

    # Step 4: Save results
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "total_pdfs_available": len(pdf_urls),
        "scraped_count": len(meetings),
        "meetings": sorted(meetings, key=lambda x: x['date'], reverse=True)
    }

    output_file = "meetings_data.json"
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"\n{'='*60}")
    print(f"✅ SCRAPING COMPLETE!")
    print(f"{'='*60}")
    print(f"📊 Results:")
    print(f"  - Total PDFs found: {len(pdf_urls)}")
    print(f"  - Meetings scraped: {len(meetings)}")
    print(f"  - Output file: {output_file}")
    print(f"  - Meetings with food signals: {sum(1 for m in meetings if m['food_confidence'] > 0)}")
    print(f"\n💡 Next steps:")
    print(f"  1. Review {output_file}")
    print(f"  2. Copy to board-minutes-site/data/meetings.json")
    print(f"  3. Open index.html in a browser")
    print(f"\n🔄 To scrape all {len(pdf_urls)} PDFs, change SAMPLE_PDF_COUNT in the script")


if __name__ == "__main__":
    main()
