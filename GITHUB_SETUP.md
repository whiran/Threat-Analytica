# GitHub Repository Setup Guide

## Repository Name: **Threat-Analytica**

Your code has been committed locally. Follow these steps to push to GitHub:

---

## Option 1: Using GitHub Web Interface (Recommended)

### Step 1: Create Repository on GitHub
1. Go to [https://github.com/new](https://github.com/new)
2. Fill in the details:
   - **Repository name**: `Threat-Analytica`
   - **Description**: `Cybersecurity RSS Feed Monitoring with Threat Intelligence Dashboard - POC application for ingesting security feeds, detecting CVEs, and visualizing metrics`
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click **Create repository**

### Step 2: Push Your Code
After creating the repository, GitHub will show you commands. Use these:

```bash
# Add the remote repository
git remote add origin https://github.com/whiran/Threat-Analytica.git

# Push your code to GitHub
git push -u origin main
```

**Run these commands in your terminal** (in `e:\Cybersecurity\Apps\RSS`):

```powershell
git remote add origin https://github.com/whiran/Threat-Analytica.git
git push -u origin main
```

You'll be prompted to authenticate with GitHub (browser or token).

---

## Option 2: Using GitHub CLI (If Installed)

If you have GitHub CLI (`gh`) installed and authenticated:

```bash
# Create repository and push in one command
gh repo create Threat-Analytica --public --source=. --remote=origin --push

# Or for private repository
gh repo create Threat-Analytica --private --source=. --remote=origin --push
```

---

## What's Included in the Repository

✅ All source code files:
- `app.py` - Streamlit dashboard
- `ingestion.py` - Feed orchestrator
- `scraper.py` - RSS parser
- `analyzer.py` - CVE & NLP analysis
- `models.py` - Database models
- `config.py` - Configuration
- `utils.py` - Helper functions
- `populate_sample_data.py` - Sample data generator
- `database.py` - DB session management

✅ Documentation:
- `README.md` - Comprehensive installation & usage guide
- `requirements.txt` - Python dependencies
- `.gitignore` - Git exclusions
- `launch_dashboard.bat` - Windows launcher

✅ Excluded (via .gitignore):
- `venv/` - Virtual environment
- `*.db` - SQLite database files
- `__pycache__/` - Python cache
- IDE configuration files

---

## Repository Description Suggestions

**Short Description**:
> Cybersecurity threat intelligence dashboard for RSS feed monitoring, CVE detection, and NLP-based analysis

**Topics/Tags** (add these on GitHub):
- `cybersecurity`
- `threat-intelligence`
- `rss-feed`
- `cve-detection`
- `nlp`
- `streamlit`
- `dashboard`
- `python`
- `spacy`
- `security-monitoring`

---

## After Pushing

### Add a Repository Badge
Add this to the top of your README.md:

```markdown
# 🛡️ Threat Analytica

[![GitHub](https://img.shields.io/badge/GitHub-Threat--Analytica-blue?logo=github)](https://github.com/whiran/Threat-Analytica)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B.svg)](https://streamlit.io/)
```

### Enable GitHub Pages (Optional)
You could showcase screenshots or documentation using GitHub Pages.

---

## Next Steps After Push

1. **Add Project Screenshot**: Capture a screenshot of your dashboard and add to README
2. **Create Release**: Tag version `v1.0.0` for the POC
3. **Add Issues/Projects**: Track future enhancements
4. **Star the Repository**: Make it easier to find

---

## Troubleshooting

### Authentication Required
If prompted for credentials:
- **Username**: `whiran`
- **Password**: Use a [Personal Access Token](https://github.com/settings/tokens) instead of password

### Remote Already Exists
If you get "remote origin already exists":
```bash
git remote remove origin
git remote add origin https://github.com/whiran/Threat-Analytica.git
```

### Permission Denied
Ensure you're authenticated with GitHub:
```bash
gh auth login
```
