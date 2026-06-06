# 🎯 AI Resume & Job Matcher

A full-stack Flask web application that helps job seekers analyse their resume against job descriptions, calculate match scores, identify skill gaps, and get personalised AI recommendations.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![SQLite](https://img.shields.io/badge/Database-SQLite-orange) ![License](https://img.shields.io/badge/License-MIT-red)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Auth | Register, Login, Session management |
| 📄 Resume Upload | PDF & TXT, auto text extraction, skill detection |
| 🔍 Job Matcher | Paste any JD, get instant match score |
| 🧠 AI Skill Extraction | Detects 200+ skills across 7 categories |
| 📊 Match Score Engine | Percentage match, matched & missing skills |
| 💡 AI Recommendations | Personalised tips to improve your score |
| 🗺️ Skill Roadmap | Week-by-week learning plan for gaps |
| 🤖 ATS Checker | Score your resume for ATS compatibility |
| ✍️ Improvement Suggestions | Before/after resume rewrite examples |
| 📈 Analytics Dashboard | Charts, trends, skill gap statistics |
| 📥 PDF Reports | Download full analysis as PDF |

---

## 🚀 Quick Start (Local)

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/ai-resume-matcher.git
cd ai-resume-matcher
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed demo data (optional but recommended)
```bash
python seed_demo.py
```
This creates a demo account:
- **Email:** demo@resumeai.com
- **Password:** demo123

### 5. Run the app
```bash
python app.py
```
Open **http://localhost:5000**

---

## 📁 Project Structure

```
ai_resume_matcher/
├── app.py                  # Flask app factory + entry point
├── extensions.py           # db, login_manager, bcrypt
├── models.py               # SQLAlchemy models
├── nlp_engine.py           # Skill extraction, scoring, recommendations
├── seed_demo.py            # Demo data seeder
├── requirements.txt
├── Procfile                # For Render/Railway
├── render.yaml             # One-click Render deploy
├── routes/
│   ├── auth.py             # Login, Register, Logout
│   ├── dashboard.py        # Home dashboard
│   ├── resume.py           # Upload, view, delete resumes
│   ├── jobs.py             # Add jobs, run analysis API
│   ├── analytics.py        # Charts and stats
│   └── reports.py          # PDF report generation
├── templates/
│   ├── base.html           # Master layout (black/red theme)
│   ├── auth/               # login.html, register.html
│   ├── dashboard/          # index.html
│   ├── resume/             # index.html, upload.html, view.html
│   ├── jobs/               # index.html, add.html, match.html, analysis.html
│   ├── analytics/          # index.html
│   └── reports/            # index.html
└── static/
    ├── uploads/            # Uploaded resumes (gitignored)
    └── sample_resume.txt   # Demo resume for testing
```

---

## 🌐 Deploy to Render (Free)

1. Push code to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Render auto-detects `render.yaml` — click **Deploy**
5. After deploy, open the Shell tab and run: `python seed_demo.py`

> **Note:** Render's free tier uses an ephemeral filesystem — uploaded files reset on redeploy. For production, use AWS S3 or Cloudinary for file storage.

---

## 🌐 Deploy to Railway

```bash
npm install -g @railway/cli
railway login
railway init
railway up
```

---

## 🔑 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | dev key | Flask session secret (change in prod!) |
| `DATABASE_URL` | `sqlite:///resume_matcher.db` | DB connection string |
| `PORT` | 5000 | Server port (auto-set by Render/Railway) |

---

## 🗄️ Database Schema

```
users              — id, username, email, password_hash, full_name
resumes            — id, user_id, filename, extracted_text, extracted_skills (JSON), ats_score
job_descriptions   — id, user_id, title, company, description, required_skills (JSON)
analysis_results   — id, resume_id, job_id, match_score, matched_skills, missing_skills, recommendations
reports            — id, user_id, analysis_id, filename
```

---

## 🧠 How Skill Extraction Works

The NLP engine uses regex-based keyword matching against a database of **200+ skills** across 7 categories:

- 💻 Programming Languages (Python, Java, TypeScript…)
- 🔧 Frameworks (React, Django, FastAPI, Spring…)
- 🗄️ Databases (PostgreSQL, MongoDB, Redis…)
- ☁️ Cloud & DevOps (AWS, Docker, Kubernetes, Terraform…)
- 🛠️ Tools (Git, Jira, Postman, Figma…)
- 📊 Data Science (ML, NLP, Pandas, Spark…)
- 🤝 Soft Skills (Leadership, Agile, Scrum…)

No external NLP models required — works offline, no GPU needed.

---

## 📸 Tech Stack

- **Backend:** Python 3.9+, Flask 3.0, SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Frontend:** Vanilla HTML/CSS/JS, Chart.js, Font Awesome
- **Database:** SQLite (dev) / PostgreSQL (prod)
- **PDF Parsing:** pdfplumber
- **PDF Reports:** ReportLab
- **Deployment:** Gunicorn, Render, Railway

---

## 📄 License

MIT License — free to use, fork, and build on.

---

## 🤝 Contributing

PRs welcome! Please open an issue first for major changes.
