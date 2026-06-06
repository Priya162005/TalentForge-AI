"""
Seed script — run once to create demo user and sample data.
Usage: python seed_demo.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from extensions import db, bcrypt
from models import User, Resume, JobDescription, AnalysisResult
from nlp_engine import extract_skills, match_score, ats_score, detect_sections, \
    recommendations, skill_roadmap, improvement_suggestions

SAMPLE_RESUME = open(os.path.join(os.path.dirname(__file__), 'static', 'sample_resume.txt')).read()

SAMPLE_JD = """
We are looking for a Senior Backend Engineer to join our platform team.

Requirements:
- 4+ years Python experience with Django or FastAPI
- Strong SQL skills (PostgreSQL preferred)
- Experience with AWS cloud services (EC2, S3, Lambda, RDS)
- Docker and Kubernetes for container orchestration
- CI/CD pipelines using GitHub Actions or Jenkins
- Redis caching and message queues (Kafka or RabbitMQ)
- REST API design best practices
- Git version control and code review experience
- Terraform for infrastructure as code

Nice to have:
- Elasticsearch experience
- Kubernetes (k8s) cluster management
- GraphQL API development
- Microservices architecture
- Agile / Scrum methodology
"""


def seed():
    app = create_app()
    with app.app_context():
        # Demo user
        if not User.query.filter_by(email='demo@resumeai.com').first():
            user = User(
                username='demo',
                email='demo@resumeai.com',
                full_name='Demo User',
                password_hash=bcrypt.generate_password_hash('demo123').decode()
            )
            db.session.add(user)
            db.session.flush()
            uid = user.id
        else:
            user = User.query.filter_by(email='demo@resumeai.com').first()
            uid  = user.id
            print("Demo user already exists — refreshing data.")

        # Resume
        if not Resume.query.filter_by(user_id=uid).first():
            secs   = detect_sections(SAMPLE_RESUME)
            skills = extract_skills(SAMPLE_RESUME)
            score, _ = ats_score(SAMPLE_RESUME, secs)
            r = Resume(
                user_id=uid,
                filename='sample_resume.txt',
                original_filename='John_Doe_Resume.txt',
                extracted_text=SAMPLE_RESUME,
                extracted_skills=json.dumps(skills),
                sections_found=json.dumps(secs),
                ats_score=score,
                word_count=len(SAMPLE_RESUME.split())
            )
            db.session.add(r)
            db.session.flush()

            # Job
            j_skills = extract_skills(SAMPLE_JD)
            j = JobDescription(
                user_id=uid,
                title='Senior Backend Engineer',
                company='TechCorp Inc.',
                description=SAMPLE_JD,
                required_skills=json.dumps(j_skills)
            )
            db.session.add(j)
            db.session.flush()

            # Analysis
            ms, matched, missing = match_score(skills, j_skills)
            a_score, _ = ats_score(SAMPLE_RESUME, secs)
            recs  = recommendations(matched, missing, ms)
            road  = skill_roadmap(missing)
            imprs = improvement_suggestions(SAMPLE_RESUME, secs)

            a = AnalysisResult(
                user_id=uid, resume_id=r.id, job_id=j.id,
                match_score=ms,
                matched_skills=json.dumps(matched),
                missing_skills=json.dumps(missing),
                recommendations=json.dumps(recs),
                skill_roadmap=json.dumps(road),
                ats_score=a_score,
                improvement_suggestions=json.dumps(imprs)
            )
            db.session.add(a)

        db.session.commit()
        print("✅ Demo data seeded successfully!")
        print("   Email:    demo@resumeai.com")
        print("   Password: demo123")


if __name__ == '__main__':
    seed()
