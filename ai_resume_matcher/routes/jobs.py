import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from extensions import db
from models import JobDescription, Resume, AnalysisResult
from nlp_engine import (extract_skills, match_score, ats_score, detect_sections,
                         recommendations, skill_roadmap, improvement_suggestions)

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/jobs")
@login_required
def index():
    jobs = JobDescription.query.filter_by(user_id=current_user.id).order_by(JobDescription.created_at.desc()).all()
    return render_template("jobs/index.html", jobs=jobs)


@jobs_bp.route("/jobs/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        title   = request.form.get("title","").strip()
        company = request.form.get("company","").strip()
        desc    = request.form.get("description","").strip()
        if not title or not desc:
            flash("Title and description are required.", "error")
            return render_template("jobs/add.html")
        skills = extract_skills(desc)
        j = JobDescription(user_id=current_user.id, title=title, company=company,
                            description=desc, required_skills=json.dumps(skills))
        db.session.add(j)
        db.session.commit()
        flash("Job saved!", "success")
        return redirect(url_for("jobs.match", job_id=j.id))
    return render_template("jobs/add.html")


@jobs_bp.route("/jobs/<int:job_id>/delete", methods=["POST"])
@login_required
def delete(job_id):
    j = JobDescription.query.filter_by(id=job_id, user_id=current_user.id).first_or_404()
    db.session.delete(j)
    db.session.commit()
    flash("Job deleted.", "success")
    return redirect(url_for("jobs.index"))


@jobs_bp.route("/jobs/<int:job_id>/match")
@login_required
def match(job_id):
    j       = JobDescription.query.filter_by(id=job_id, user_id=current_user.id).first_or_404()
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    j_skills = json.loads(j.required_skills or "{}")
    return render_template("jobs/match.html", job=j, resumes=resumes, job_skills=j_skills)


@jobs_bp.route("/api/analyze", methods=["POST"])
@login_required
def analyze():
    data      = request.get_json() or {}
    resume_id = data.get("resume_id")
    job_id    = data.get("job_id")
    if not resume_id or not job_id:
        return jsonify({"error": "resume_id and job_id required"}), 400

    r = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first()
    j = JobDescription.query.filter_by(id=job_id, user_id=current_user.id).first()
    if not r or not j:
        return jsonify({"error": "Not found"}), 404

    r_skills = json.loads(r.extracted_skills or "{}")
    j_skills = json.loads(j.required_skills  or "{}")
    score, matched, missing = match_score(r_skills, j_skills)

    secs = json.loads(r.sections_found or "{}")
    a_score, a_fb = ats_score(r.extracted_text or "", secs)

    recs  = recommendations(matched, missing, score)
    road  = skill_roadmap(missing)
    imprs = improvement_suggestions(r.extracted_text or "", secs)

    result = AnalysisResult(
        user_id=current_user.id, resume_id=resume_id, job_id=job_id,
        match_score=score, matched_skills=json.dumps(matched),
        missing_skills=json.dumps(missing), recommendations=json.dumps(recs),
        skill_roadmap=json.dumps(road), ats_score=a_score,
        improvement_suggestions=json.dumps(imprs)
    )
    db.session.add(result)
    db.session.commit()

    return jsonify({
        "analysis_id": result.id,
        "match_score": score,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendations": recs,
        "skill_roadmap": road,
        "ats_score": a_score,
        "ats_feedback": a_fb,
        "improvement_suggestions": imprs,
        "resume_skills": r_skills,
        "job_skills": j_skills,
    })


@jobs_bp.route("/analysis/<int:aid>")
@login_required
def analysis_detail(aid):
    a = AnalysisResult.query.filter_by(id=aid, user_id=current_user.id).first_or_404()
    return render_template("jobs/analysis.html",
        analysis=a,
        matched_skills  = json.loads(a.matched_skills or "[]"),
        missing_skills  = json.loads(a.missing_skills or "[]"),
        recommendations = json.loads(a.recommendations or "[]"),
        roadmap         = json.loads(a.skill_roadmap or "[]"),
        improvements    = json.loads(a.improvement_suggestions or "[]"))
