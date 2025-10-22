# Deployment Guide

This guide walks you through deploying the New Trier Board Minutes Tracker to the web.

## Deployment Options

We recommend three free hosting options:

1. **GitHub Pages** - Best for automatic updates from git
2. **Netlify** - Easiest with drag-and-drop
3. **Other Static Hosts** - Vercel, Cloudflare Pages, etc.

---

## Option 1: GitHub Pages (Recommended)

**Pros**: Free, automatic updates when you push, custom domain support
**Cons**: Requires GitHub account

### Step-by-Step Instructions

#### 1. Push Your Code to GitHub

```bash
# If not already done:
cd /path/to/newtrier_board_minutes

# Initialize git (if needed)
git init
git add .
git commit -m "Initial commit: Board minutes tracker"

# Add remote repository
git remote add origin https://github.com/mavericksolutions7/newtrier_board_minutes.git

# Push to GitHub
git branch -M main
git push -u origin main
```

#### 2. Enable GitHub Pages

1. Go to your repository on GitHub
2. Click **Settings** (top right)
3. Scroll down to **Pages** (left sidebar)
4. Under "Source", select:
   - **Branch**: `main`
   - **Folder**: `/board-minutes-site` or `/root`
5. Click **Save**

#### 3. Configure for Subdirectory (if needed)

If you selected `/root`, GitHub will serve from the root directory. You need to move files:

```bash
# Move website files to root
mv board-minutes-site/* .
mv board-minutes-site/data .
rmdir board-minutes-site

# Commit changes
git add .
git commit -m "Move site to root for GitHub Pages"
git push
```

**OR** keep the structure and select `/board-minutes-site` in GitHub Pages settings.

#### 4. Access Your Site

After 1-2 minutes, your site will be live at:
```
https://mavericksolutions7.github.io/newtrier_board_minutes/
```

#### 5. Custom Domain (Optional)

1. Buy a domain (e.g., `newtrier-tracker.com`)
2. In GitHub Pages settings, add your custom domain
3. Configure DNS:
   - Add CNAME record: `www` → `mavericksolutions7.github.io`
   - Add A records for apex domain:
     ```
     185.199.108.153
     185.199.109.153
     185.199.110.153
     185.199.111.153
     ```

### Updating Your Site

```bash
# Update data
python3 board-minutes-scraper.py
cp meetings_data.json board-minutes-site/data/meetings.json

# Push changes
git add board-minutes-site/data/meetings.json
git commit -m "Update meeting data - $(date +%Y-%m-%d)"
git push

# Site updates automatically in 1-2 minutes!
```

---

## Option 2: Netlify (Fastest Setup)

**Pros**: Instant deployment, automatic HTTPS, great UI
**Cons**: None really!

### Method A: Drag and Drop

1. Go to [https://app.netlify.com/drop](https://app.netlify.com/drop)
2. Drag the `board-minutes-site` folder onto the page
3. Done! You get a URL like `https://random-name-12345.netlify.app`

### Method B: GitHub Integration

1. Sign up at [netlify.com](https://netlify.com)
2. Click "New site from Git"
3. Connect to GitHub
4. Select your repository
5. Configure build settings:
   - **Base directory**: `board-minutes-site`
   - **Publish directory**: `board-minutes-site`
6. Click "Deploy site"

Your site will be live in seconds at:
```
https://your-site-name.netlify.app
```

### Custom Domain on Netlify

1. Go to Site Settings → Domain Management
2. Click "Add custom domain"
3. Follow DNS configuration instructions
4. SSL certificate is automatic!

### Updating Your Netlify Site

**Method A (Drag and Drop)**: Re-drag the folder to update

**Method B (GitHub)**: Just push to GitHub:
```bash
git push
# Netlify rebuilds automatically!
```

---

## Option 3: Vercel

**Similar to Netlify but optimized for Next.js (not needed here)**

1. Sign up at [vercel.com](https://vercel.com)
2. Click "New Project"
3. Import from GitHub
4. Configure:
   - **Framework Preset**: Other
   - **Root Directory**: `board-minutes-site`
5. Deploy!

URL: `https://your-site.vercel.app`

---

## Option 4: Cloudflare Pages

1. Sign up at [pages.cloudflare.com](https://pages.cloudflare.com)
2. Create new project
3. Connect to GitHub
4. Configure:
   - **Build directory**: `board-minutes-site`
5. Deploy!

**Bonus**: Cloudflare has excellent free CDN and DDoS protection.

---

## Testing Locally

Before deploying, test locally:

### Method 1: Python HTTP Server
```bash
cd board-minutes-site
python3 -m http.server 8000
# Visit http://localhost:8000
```

### Method 2: Node HTTP Server
```bash
cd board-minutes-site
npx http-server
# Visit http://localhost:8080
```

### Method 3: Direct File
```bash
open board-minutes-site/index.html
# Works but CORS may block JSON loading
```

---

## Troubleshooting

### Issue: Site loads but no data

**Cause**: JSON file not loading

**Solutions**:
1. Check `data/meetings.json` exists
2. Open browser console (F12) for errors
3. Verify file path in `app.js`:
   ```javascript
   fetch('data/meetings.json')  // Should work for most hosts
   ```

### Issue: GitHub Pages shows 404

**Cause**: Wrong directory structure

**Solutions**:
1. Ensure `index.html` is in the root of your selected folder
2. Check GitHub Pages settings → correct branch and folder
3. Wait 2-3 minutes after enabling Pages

### Issue: Styles not loading

**Cause**: Incorrect file paths

**Solutions**:
1. For subdirectory deployment, update paths:
   ```html
   <!-- In index.html -->
   <link rel="stylesheet" href="./styles.css">
   <script src="./app.js"></script>
   ```
2. Or use absolute paths with your domain

### Issue: API keys in browser console

**Cause**: API keys exposed in scraper code

**Solution**: API keys are only used in the Python scraper (server-side).
The website doesn't need or expose any API keys - it only reads the JSON file!

---

## Automation

### Auto-Update with GitHub Actions

Create `.github/workflows/update-data.yml`:

```yaml
name: Update Board Minutes Data

on:
  schedule:
    - cron: '0 0 1 * *'  # Monthly on the 1st
  workflow_dispatch:  # Manual trigger

jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: pip install requests

      - name: Run scraper
        env:
          FIRECRAWL_API_KEY: ${{ secrets.FIRECRAWL_API_KEY }}
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: python3 board-minutes-scraper.py

      - name: Update website data
        run: cp meetings_data.json board-minutes-site/data/meetings.json

      - name: Commit and push
        run: |
          git config user.name "GitHub Actions Bot"
          git config user.email "actions@github.com"
          git add board-minutes-site/data/meetings.json
          git commit -m "Auto-update meeting data - $(date +%Y-%m-%d)"
          git push
```

Add secrets in GitHub: Settings → Secrets → New repository secret

---

## Best Practices

1. **Keep it simple**: Static files = fast, secure, cheap
2. **Update monthly**: Run scraper after each board meeting
3. **Monitor size**: If JSON gets huge (>1MB), consider pagination
4. **Backup data**: Keep `meetings_data.json` in version control
5. **Test locally**: Always test before pushing live

---

## Cost Breakdown

| Service | Cost | Bandwidth | SSL | Custom Domain |
|---------|------|-----------|-----|---------------|
| GitHub Pages | FREE | 100GB/month | ✓ | ✓ |
| Netlify | FREE | 100GB/month | ✓ | ✓ |
| Vercel | FREE | 100GB/month | ✓ | ✓ |
| Cloudflare | FREE | Unlimited | ✓ | ✓ |

**This project will never cost you money to host!**

---

## Next Steps

1. Choose a deployment option above
2. Follow the step-by-step instructions
3. Test your live site
4. Set up monthly data updates
5. Share the URL with stakeholders!

---

## Questions?

- Check the main [README.md](README.md)
- Review [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
- Open an issue on GitHub

**You've got this!** Static site deployment is easy.
