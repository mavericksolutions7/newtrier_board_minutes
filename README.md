# New Trier Board Minutes Tracker

**Automatically track and analyze school board meeting minutes with AI-powered food service signal detection**

## Overview

This project monitors New Trier Township High School District 203 board meeting minutes, with special focus on tracking food service operations, Quest Food Services mentions, and cafeteria-related contracts.

## Features

- **Automated PDF Scraping**: Uses Firecrawl to extract text from 80+ board meeting PDFs (2021-2025)
- **AI Analysis**: Claude AI automatically analyzes each meeting to extract:
  - Meeting date and summary (6-10 bullet points)
  - Budget items with dollar amounts
  - Food service confidence scores (0-100%)
  - Evidence quotes for food-related discussions
- **Interactive Website**: Beautiful searchable interface with:
  - Filter by year, search terms, and confidence scores
  - Real-time statistics dashboard
  - Responsive design (desktop/tablet/mobile)
  - Direct links to original PDF documents

## Project Structure

```
newtrier_board_minutes/
├── board-minutes-scraper.py   # Python scraper using Firecrawl + Claude API
├── meetings_data.json          # Raw scraped data
├── board-minutes-site/         # Static website
│   ├── index.html              # Main page
│   ├── app.js                  # Application logic
│   ├── styles.css              # Styling
│   └── data/
│       └── meetings.json       # Website data (copy of meetings_data.json)
├── README.md                   # This file
├── DEPLOYMENT.md               # Deployment guide
└── PROJECT_SUMMARY.md          # High-level overview
```

## Quick Start

### Prerequisites

- Python 3.7+
- Firecrawl API key (optional - uses mock data if not set)
- Anthropic API key (optional - uses mock analysis if not set)

### Running the Scraper

1. **Set API keys** (optional):
   ```bash
   export FIRECRAWL_API_KEY="your_firecrawl_key"
   export ANTHROPIC_API_KEY="your_anthropic_key"
   ```

2. **Run the scraper**:
   ```bash
   python3 board-minutes-scraper.py
   ```

3. **View results**:
   - Scraper generates `meetings_data.json`
   - Copy to `board-minutes-site/data/meetings.json` if not done automatically

### Viewing the Website

1. **Open locally**:
   ```bash
   cd board-minutes-site
   python3 -m http.server 8000
   # Visit http://localhost:8000
   ```

2. **Or simply open**:
   ```bash
   open board-minutes-site/index.html
   ```

## How It Works

### 1. Scraping Process

```python
# The scraper follows these steps:
1. Map the board minutes page to find all PDF URLs
2. Extract text content from each PDF using Firecrawl
3. Send content to Claude API for analysis
4. Generate structured JSON with:
   - Meeting summaries
   - Budget items
   - Food confidence scores
   - Evidence quotes
```

### 2. Food Confidence Scoring

The AI assigns confidence scores based on:

- **0%**: No mention of food/cafeteria/meals
- **25%**: Indirect mention (budget line items only)
- **50%**: Brief mention in passing
- **75%**: Substantial discussion of food services
- **100%**: Major focus on Quest Food Services, cafeteria operations, or food contracts

### 3. Website Features

- **Smart Filtering**:
  - Filter by year (2021-2025)
  - Search across summaries, budget items, and evidence
  - Toggle "Food Signals Only"
  - Set minimum confidence threshold

- **Statistics Dashboard**:
  - Total meetings loaded
  - Number with food signals
  - Average confidence score
  - Currently displayed count

- **Meeting Cards**:
  - Color-coded by confidence level
  - Budget items with dollar amounts
  - Evidence quotes for food discussions
  - Links to original PDF documents

## Updating Data

### Monthly Update Process

1. **Run the scraper**:
   ```bash
   python3 board-minutes-scraper.py
   ```

2. **Update website data**:
   ```bash
   cp meetings_data.json board-minutes-site/data/meetings.json
   ```

3. **Commit and push**:
   ```bash
   git add board-minutes-site/data/meetings.json
   git commit -m "Update board minutes data - $(date +%Y-%m-%d)"
   git push
   ```

4. **If using GitHub Pages**: Changes go live automatically!

## Sample Data

This repository includes sample data from 3 recent meetings:

1. **September 22, 2025**: Closed session (0% food confidence)
2. **June 2, 2025**: Full meeting with Quest Food Services discussion (75% confidence)
3. **May 12, 2025**: Budget workshop with food services line item (75% confidence)

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for step-by-step deployment instructions for:
- GitHub Pages (free, automatic updates)
- Netlify (drag-and-drop deployment)
- Other static hosting providers

## Technical Details

- **Zero Dependencies**: Pure HTML/CSS/JavaScript - no frameworks needed
- **Lightweight**: Total site size ~60KB
- **Fast**: Static files, instant loading
- **Accessible**: Responsive design, semantic HTML
- **Maintainable**: Well-commented code, clear structure

## API Keys

### Getting API Keys

1. **Firecrawl**: Sign up at [firecrawl.dev](https://firecrawl.dev)
2. **Anthropic**: Sign up at [console.anthropic.com](https://console.anthropic.com)

### Using Mock Data

If API keys are not set, the scraper uses built-in mock data:
- 3 sample meetings from 2025
- Realistic meeting content
- Varied food confidence scores (0%, 75%, 75%)

This is perfect for:
- Testing the website interface
- Demonstrating the project
- Development without API costs

## Contributing

This is a personal project, but suggestions are welcome! Open an issue or submit a pull request.

## License

MIT License - feel free to use this for your own school district tracking needs!

## Questions?

Check out:
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - High-level overview
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment instructions
- The code comments - extensively documented!

---

**Built with**: Python, Firecrawl, Claude AI, HTML/CSS/JavaScript
**Target**: New Trier Township High School District 203
**Purpose**: Track food service operations and board meeting discussions
