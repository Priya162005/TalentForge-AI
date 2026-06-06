import os, json
from io import BytesIO
from flask import Blueprint, send_file, abort, render_template
from flask_login import login_required, current_user
from models import AnalysisResult, Report
from extensions import db
from datetime import datetime

reports_bp = Blueprint("reports", __name__)


def _make_pdf(analysis):
    """Generate a PDF report using reportlab."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                             topMargin=20*mm, bottomMargin=20*mm)

    RED   = colors.HexColor("#e63946")
    BLACK = colors.HexColor("#0d0d0d")
    GRAY  = colors.HexColor("#555555")
    LIGHT = colors.HexColor("#f8f8f8")

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=styles["Title"],
                                  textColor=RED, fontSize=22, spaceAfter=4)
    h2_style    = ParagraphStyle("h2", parent=styles["Heading2"],
                                  textColor=BLACK, fontSize=13, spaceBefore=12, spaceAfter=4)
    body_style  = ParagraphStyle("body", parent=styles["Normal"],
                                  textColor=GRAY, fontSize=10, spaceAfter=3)

    matched = json.loads(analysis.matched_skills or "[]")
    missing = json.loads(analysis.missing_skills or "[]")
    recs    = json.loads(analysis.recommendations or "[]")
    road    = json.loads(analysis.skill_roadmap or "[]")

    elements = []

    # Header
    elements.append(Paragraph("AI Resume & Job Matcher", title_style))
    elements.append(Paragraph("Analysis Report", ParagraphStyle("sub", fontSize=12, textColor=GRAY, spaceAfter=6)))
    elements.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')}", body_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=RED, spaceAfter=10))

    # Scores
    elements.append(Paragraph("Score Summary", h2_style))
    score_data = [
        ["Metric", "Score"],
        ["Match Score", f"{analysis.match_score:.1f}%"],
        ["ATS Score",   f"{analysis.ats_score:.1f}/100"],
        ["Job Title",   analysis.job.title if analysis.job else "N/A"],
        ["Resume",      analysis.resume.original_filename if analysis.resume else "N/A"],
    ]
    t = Table(score_data, colWidths=[90*mm, 80*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), RED),
        ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
        ("FONTSIZE",   (0,0), (-1,-1), 10),
        ("GRID",       (0,0), (-1,-1), 0.5, colors.lightgrey),
        ("BACKGROUND", (0,1), (-1,-1), LIGHT),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, LIGHT]),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 8))

    # Matched skills
    elements.append(Paragraph("Matched Skills ✓", h2_style))
    if matched:
        rows = [matched[i:i+4] for i in range(0, len(matched), 4)]
        mt = Table([[Paragraph(c, body_style) for c in row] for row in rows])
        mt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1), colors.HexColor("#e8f5e9")),
                                  ("GRID",(0,0),(-1,-1),0.3,colors.lightgrey)]))
        elements.append(mt)
    else:
        elements.append(Paragraph("No matched skills found.", body_style))
    elements.append(Spacer(1, 6))

    # Missing skills
    elements.append(Paragraph("Missing Skills ✗", h2_style))
    if missing:
        rows = [missing[i:i+4] for i in range(0, len(missing), 4)]
        mt = Table([[Paragraph(c, body_style) for c in row] for row in rows])
        mt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1), colors.HexColor("#fce4e4")),
                                  ("GRID",(0,0),(-1,-1),0.3,colors.lightgrey)]))
        elements.append(mt)
    else:
        elements.append(Paragraph("No missing skills — perfect match!", body_style))
    elements.append(Spacer(1, 6))

    # Recommendations
    elements.append(Paragraph("AI Recommendations", h2_style))
    for rec in recs:
        elements.append(Paragraph(f"<b>{rec.get('icon','')} {rec.get('title','')}</b>", body_style))
        elements.append(Paragraph(rec.get("detail",""), body_style))
        elements.append(Spacer(1, 3))

    # Roadmap
    if road:
        elements.append(Paragraph("Skill Gap Roadmap", h2_style))
        for week in road:
            elements.append(Paragraph(
                f"<b>Week {week['week']}: {week['name']}</b> — {', '.join(week['skills'])}",
                body_style))

    doc.build(elements)
    buf.seek(0)
    return buf


@reports_bp.route("/report/<int:aid>")
@login_required
def download(aid):
    a = AnalysisResult.query.filter_by(id=aid, user_id=current_user.id).first_or_404()
    buf = _make_pdf(a)
    filename = f"report_analysis_{aid}.pdf"
    return send_file(buf, as_attachment=True, download_name=filename, mimetype="application/pdf")


@reports_bp.route("/reports")
@login_required
def index():
    analyses = (AnalysisResult.query
                .filter_by(user_id=current_user.id)
                .order_by(AnalysisResult.created_at.desc()).all())
    return render_template("reports/index.html", analyses=analyses)
