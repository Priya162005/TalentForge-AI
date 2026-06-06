import json
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import Resume, JobDescription, AnalysisResult
from extensions import db
from sqlalchemy import func

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def index():
    uid = current_user.id
    total_resumes  = Resume.query.filter_by(user_id=uid).count()
    total_jobs     = JobDescription.query.filter_by(user_id=uid).count()
    total_analyses = AnalysisResult.query.filter_by(user_id=uid).count()

    avg_score  = 0
    best_score = 0
    if total_analyses:
        avg_score  = round(db.session.query(func.avg(AnalysisResult.match_score)).filter_by(user_id=uid).scalar() or 0, 1)
        best_score = round(db.session.query(func.max(AnalysisResult.match_score)).filter_by(user_id=uid).scalar() or 0, 1)

    recent = AnalysisResult.query.filter_by(user_id=uid).order_by(AnalysisResult.created_at.desc()).limit(6).all()
    recent_data = []
    for a in recent:
        matched = json.loads(a.matched_skills or "[]")
        missing = json.loads(a.missing_skills or "[]")
        recent_data.append({
            "id": a.id, "job_title": a.job.title if a.job else "N/A",
            "match_score": a.match_score, "ats_score": a.ats_score,
            "matched_count": len(matched), "missing_count": len(missing),
            "created_at": a.created_at,
        })

    resumes = Resume.query.filter_by(user_id=uid).order_by(Resume.uploaded_at.desc()).limit(5).all()
    jobs    = JobDescription.query.filter_by(user_id=uid).order_by(JobDescription.created_at.desc()).limit(5).all()

    return render_template("dashboard/index.html",
        stats=dict(total_resumes=total_resumes, total_jobs=total_jobs,
                   total_analyses=total_analyses, avg_score=avg_score, best_score=best_score),
        recent_analyses=recent_data, resumes=resumes, jobs=jobs)


@dashboard_bp.route("/api/chart-data")
@login_required
def chart_data():
    uid = current_user.id
    analyses = AnalysisResult.query.filter_by(user_id=uid).order_by(AnalysisResult.created_at.asc()).limit(10).all()
    return jsonify({
        "labels":      [a.job.title[:18] if a.job else f"#{a.id}" for a in analyses],
        "match_scores":[a.match_score  for a in analyses],
        "ats_scores":  [a.ats_score    for a in analyses],
    })
