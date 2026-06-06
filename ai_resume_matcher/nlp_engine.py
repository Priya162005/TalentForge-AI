"""
NLP Engine — keyword-based skill extraction, scoring, recommendations
No spaCy dependency; works everywhere including Render/Railway/Netlify.
"""
import re
import json
from collections import Counter

# ── Skill Database ────────────────────────────────────────────────────────────
SKILL_DB = {
    "programming_languages": [
        "python","java","javascript","typescript","c++","c#","ruby","go","golang",
        "rust","swift","kotlin","php","scala","r","matlab","perl","bash","shell",
        "powershell","dart","lua","haskell","elixir","cobol","fortran","groovy",
    ],
    "frameworks": [
        "react","angular","vue","django","flask","fastapi","spring","express",
        "nodejs","node.js","next.js","nuxt","laravel","rails","asp.net",".net",
        "tensorflow","pytorch","keras","scikit-learn","bootstrap","tailwind",
        "jquery","redux","graphql","hibernate","celery","airflow","fastify",
        "nestjs","svelte","remix","gatsby","strapi",
    ],
    "databases": [
        "mysql","postgresql","postgres","sqlite","mongodb","redis","elasticsearch",
        "cassandra","dynamodb","oracle","sql server","mariadb","neo4j","firebase",
        "supabase","snowflake","bigquery","hive","couchdb","memcached","influxdb",
    ],
    "cloud_devops": [
        "aws","azure","gcp","google cloud","ec2","s3","lambda","cloudformation",
        "terraform","kubernetes","k8s","docker","helm","istio","serverless",
        "microservices","devops","jenkins","circleci","github actions","travis ci",
        "ansible","puppet","chef","nginx","linux","unix","prometheus","grafana",
        "cloudwatch","load balancer","cdn","vpc","iam",
    ],
    "tools": [
        "git","github","gitlab","bitbucket","jira","confluence","slack","postman",
        "swagger","webpack","babel","vite","gradle","maven","npm","yarn","pip",
        "conda","figma","trello","notion","intellij","vscode","xcode","vim",
    ],
    "data_science": [
        "machine learning","deep learning","nlp","natural language processing",
        "computer vision","data analysis","data visualization","statistics",
        "a/b testing","feature engineering","mlops","data mining","etl","spark",
        "hadoop","kafka","tableau","power bi","looker","dbt","pandas","numpy",
    ],
    "soft_skills": [
        "leadership","communication","teamwork","problem solving","critical thinking",
        "time management","project management","agile","scrum","kanban","mentoring",
        "negotiation","adaptability","creativity","attention to detail","collaboration",
        "stakeholder management","cross-functional","presentation",
    ],
}

# flat lookup: skill → category
_FLAT = {}
for _cat, _lst in SKILL_DB.items():
    for _s in _lst:
        _FLAT[_s] = _cat


def _norm(text: str) -> str:
    return text.lower().strip()


def extract_skills(text: str) -> dict:
    """Return {category: [skill, …]} found in text."""
    if not text:
        return {}
    t = _norm(text)
    found = {cat: [] for cat in SKILL_DB}
    for cat, skills in SKILL_DB.items():
        for skill in skills:
            pattern = r'\b' + re.escape(skill) + r'\b' if len(skill) <= 4 else re.escape(skill)
            if re.search(pattern, t):
                found[cat].append(skill)
    return {k: v for k, v in found.items() if v}


def match_score(resume_skills: dict, job_skills: dict):
    """Returns (score_pct, matched_list, missing_list)."""
    r_set = {s for lst in resume_skills.values() for s in lst}
    j_set = {s for lst in job_skills.values()  for s in lst}
    if not j_set:
        return 0.0, [], []
    matched = sorted(r_set & j_set)
    missing = sorted(j_set - r_set)
    score   = round(len(matched) / len(j_set) * 100, 1)
    return score, matched, missing


def detect_sections(text: str) -> dict:
    t = _norm(text)
    return {
        "contact":        bool(re.search(r'(email|phone|linkedin|address)', t)),
        "summary":        bool(re.search(r'(summary|objective|profile|about me)', t)),
        "experience":     bool(re.search(r'(experience|employment|work history|career)', t)),
        "education":      bool(re.search(r'(education|degree|university|college|school)', t)),
        "skills":         bool(re.search(r'(skills|technologies|competencies|expertise)', t)),
        "projects":       bool(re.search(r'(projects|portfolio|open.?source)', t)),
        "certifications": bool(re.search(r'(certif|certification|courses|training)', t)),
        "awards":         bool(re.search(r'(awards|achievements|honors|recognition)', t)),
    }


def ats_score(text: str, sections: dict):
    """Returns (score_int, [feedback_strings])."""
    score, fb = 0, []

    # Section completeness — 40 pts
    weights = {"contact":8,"summary":6,"experience":10,"education":8,"skills":8}
    for sec, pts in weights.items():
        if sections.get(sec):
            score += pts
        else:
            fb.append(f"Add a {sec.title()} section (+{pts} pts)")

    # Keyword density — 20 pts
    words   = text.lower().split()
    kw_hits = sum(1 for w in words if w in _FLAT)
    density = kw_hits / max(len(words), 1) * 100
    if   density > 3:   score += 20
    elif density > 1.5: score += 12; fb.append("Increase technical keyword density")
    else:               score += 4;  fb.append("Very low keyword density — add more technical terms")

    # Length — 15 pts
    wc = len(words)
    if   400 <= wc <= 800: score += 15
    elif 200 <= wc < 400:  score += 8;  fb.append("Resume seems short — add more detail")
    elif wc > 800:         score += 10; fb.append("Resume may be too long — aim for 1–2 pages")
    else:                  score += 2;  fb.append("Resume is very short — expand significantly")

    # Formatting — 15 pts
    if re.search(r'[•\-\*]', text):       score += 4
    else: fb.append("Use bullet points for ATS compatibility")
    if re.search(r'\b20\d\d\b', text):    score += 4
    else: fb.append("Add dates to work experience")
    if re.search(r'[\w.]+@[\w.]+\.\w+', text): score += 4
    else: fb.append("Include your email address")
    if re.search(r'[\+\d][\d\s\-\(\)]{7,}\d', text): score += 3

    # Action verbs — 10 pts
    verbs = ["developed","managed","led","created","built","designed","implemented",
             "deployed","optimized","improved","increased","reduced","achieved",
             "delivered","collaborated","architected","launched","automated"]
    vc = sum(1 for v in verbs if v in text.lower())
    if   vc >= 8: score += 10
    elif vc >= 4: score += 6
    else:         score += 2; fb.append("Use strong action verbs (led, built, optimized…)")

    return min(score, 100), fb


def recommendations(matched, missing, score):
    recs = []
    if score < 40:
        recs.append({"icon":"🚨","priority":"high","title":"Critical skill gaps",
                     "detail":f"Only {score}% match. Focus on acquiring key missing skills before applying."})
    elif score < 70:
        recs.append({"icon":"⚠️","priority":"medium","title":"Moderate skill gaps",
                     "detail":f"{score}% match. Closing a few gaps could move you to the top candidate pool."})
    else:
        recs.append({"icon":"🌟","priority":"low","title":"Strong match!",
                     "detail":f"{score}% match. Polish quantified achievements to stand out further."})

    by_cat = {}
    for s in missing[:12]:
        by_cat.setdefault(_FLAT.get(s, "other"), []).append(s)

    for cat, skills in by_cat.items():
        gain = min(20, len(skills) * 4)
        icons = {"cloud_devops":"☁️","programming_languages":"💻","frameworks":"🔧",
                 "databases":"🗄️","data_science":"📊","tools":"🛠️","soft_skills":"🤝"}
        recs.append({
            "icon": icons.get(cat, "📌"),
            "priority": "high" if cat in ("cloud_devops","programming_languages") else "medium",
            "title": f"Learn {', '.join(skills[:3])}",
            "detail": f"Adding these {cat.replace('_',' ')} skills could boost your score by ~{gain}%."
        })

    recs.append({"icon":"📂","priority":"medium","title":"Quantify your achievements",
                 "detail":"Replace vague descriptions with metrics: 'Built Flask API serving 500+ daily users, reducing latency 35%'."})
    recs.append({"icon":"🔗","priority":"low","title":"Sync your LinkedIn",
                 "detail":"Recruiters cross-check LinkedIn. Ensure it mirrors your resume and has peer recommendations."})
    return recs[:6]


def skill_roadmap(missing):
    if not missing:
        return []
    pri = ["cloud_devops","programming_languages","frameworks","databases","tools","data_science"]
    ordered = sorted(missing[:9], key=lambda s: pri.index(_FLAT.get(s,"tools")) if _FLAT.get(s,"tools") in pri else 99)
    themes  = [
        {"name":"Core Foundations",       "icon":"🔧"},
        {"name":"Cloud & DevOps",          "icon":"☁️"},
        {"name":"Integration & Practices", "icon":"🚀"},
    ]
    weeks = []
    for i in range(min(3, (len(ordered)+2)//3)):
        chunk = ordered[i*3:(i+1)*3]
        if chunk:
            t = themes[i] if i < len(themes) else {"name":f"Week {i+1}","icon":"📚"}
            weeks.append({
                "week": i+1,
                "name": t["name"],
                "icon": t["icon"],
                "skills": chunk,
                "resources": [
                    f"Official {chunk[0].title()} documentation & quickstart",
                    f"Build a small project demonstrating {chunk[0].title()}",
                    "Udemy / Coursera hands-on course (< 10 hrs)",
                ]
            })
    return weeks


def improvement_suggestions(text, sections):
    sug = []
    t   = text.lower()

    if not re.search(r'\d+[%+]|\d+\s*(users|customers|engineers|projects|teams)', t):
        sug.append({"icon":"📊","type":"achievement",
                    "current":"Worked on web development projects.",
                    "suggested":"Developed and deployed 3 Flask APIs serving 500+ daily users, cutting response time by 35%.",
                    "impact":"Quantified achievements increase interview callbacks by up to 40%."})

    for phrase in ["worked on","helped with","assisted in","participated in","involved in"]:
        if phrase in t:
            sug.append({"icon":"💬","type":"language",
                        "current":f"'{phrase.title()} [task]'",
                        "suggested":"Use strong verbs: Led / Built / Architected / Optimized [outcome]",
                        "impact":"Action verbs signal ownership and leadership to recruiters."})
            break

    if not sections.get("summary"):
        sug.append({"icon":"📝","type":"structure",
                    "current":"No professional summary.",
                    "suggested":"Full-stack engineer with 3+ yrs building Python/React apps. Led 4-person teams delivering features to 10K+ users.",
                    "impact":"Recruiters spend ~7 s on first scan — a punchy summary is critical."})

    if not sections.get("projects"):
        sug.append({"icon":"🔨","type":"content",
                    "current":"No Projects section.",
                    "suggested":"Add 2–3 projects with stack, your role, and measurable outcome.",
                    "impact":"Projects prove practical ability beyond job titles."})

    if not sections.get("skills"):
        sug.append({"icon":"🤖","type":"ats",
                    "current":"Skills buried inside job descriptions.",
                    "suggested":"Create a dedicated Skills section near the top with categorised keywords.",
                    "impact":"ATS parsers specifically scan for a skills section — improves parse accuracy 60%."})

    return sug[:5]
