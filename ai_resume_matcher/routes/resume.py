import os, json, uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import Resume
from nlp_engine import extract_skills, ats_score, detect_sections, improvement_suggestions

resume_bp = Blueprint("resume", __name__)
ALLOWED = {"pdf", "txt"}


def _allowed(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED


def _extract_text(path, original):
    text = ""
    if original.lower().endswith(".txt"):
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception:
            pass
    else:
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    t = page.extract_text()
                    if t:
                        text += t + "\n"
        except Exception:
            pass
    return text.strip()


@resume_bp.route("/resume")
@login_required
def index():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    return render_template("resume/index.html", resumes=resumes)


@resume_bp.route("/resume/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        f = request.files.get("resume")
        if not f or f.filename == "":
            flash("No file selected.", "error")
            return redirect(request.url)
        if not _allowed(f.filename):
            flash("Only PDF and TXT files allowed.", "error")
            return redirect(request.url)

        orig = secure_filename(f.filename)
        uid_name = f"{uuid.uuid4().hex}_{orig}"
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], uid_name)
        f.save(path)

        text = _extract_text(path, orig)
        if not text:
            os.remove(path)
            flash("Could not extract text. Use a text-based PDF.", "error")
            return redirect(request.url)

        secs   = detect_sections(text)
        skills = extract_skills(text)
        score, _ = ats_score(text, secs)

        r = Resume(user_id=current_user.id, filename=uid_name, original_filename=orig,
                   extracted_text=text, extracted_skills=json.dumps(skills),
                   sections_found=json.dumps(secs), ats_score=score,
                   word_count=len(text.split()))
        db.session.add(r)
        db.session.commit()
        flash("Resume uploaded & analysed!", "success")
        return redirect(url_for("resume.view", resume_id=r.id))

    return render_template("resume/upload.html")


@resume_bp.route("/resume/<int:resume_id>")
@login_required
def view(resume_id):
    r    = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    secs = json.loads(r.sections_found or "{}")
    skls = json.loads(r.extracted_skills or "{}")
    _, fb = ats_score(r.extracted_text or "", secs)
    impr = improvement_suggestions(r.extracted_text or "", secs)
    return render_template("resume/view.html", resume=r, skills=skls, sections=secs,
                           ats_feedback=fb, improvements=impr)


@resume_bp.route("/resume/<int:resume_id>/delete", methods=["POST"])
@login_required
def delete(resume_id):
    r = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], r.filename)
    if os.path.exists(path):
        os.remove(path)
    db.session.delete(r)
    db.session.commit()
    flash("Resume deleted.", "success")
    return redirect(url_for("resume.index"))
