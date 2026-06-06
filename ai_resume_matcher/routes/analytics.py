import json
from collections import Counter
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import AnalysisResult

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/analytics")
@login_required
def index():
    analyses = AnalysisResult.query.filter_by(user_id=current_user.id).order_by(AnalysisResult.created_at.desc()).all()
    n = len(analyses)
    avg_score = round(sum(a.match_score for a in analyses)/max(n,1),1)
    best_score = max((a.match_score for a in analyses), default=0)
    avg_ats = round(sum(a.ats_score for a in analyses)/max(n,1),1)

    all_matched, all_missing = [], []
    for a in analyses:
        all_matched.extend(json.loads(a.matched_skills or "[]"))
        all_missing.extend(json.loads(a.missing_skills or "[]"))

    top_matched = [{"skill":k,"count":v} for k,v in Counter(all_matched).most_common(10)]
    top_missing = [{"skill":k,"count":v} for k,v in Counter(all_missing).most_common(10)]

    ranges = {"0-20":0,"21-40":0,"41-60":0,"61-80":0,"81-100":0}
    for a in analyses:
        s = a.match_score
        if s<=20: ranges["0-20"]+=1
        elif s<=40: ranges["21-40"]+=1
        elif s<=60: ranges["41-60"]+=1
        elif s<=80: ranges["61-80"]+=1
        else: ranges["81-100"]+=1

    timeline = [{"date":a.created_at.strftime("%b %d"),"score":a.match_score,
                 "job":a.job.title[:20] if a.job else "N/A"}
                for a in reversed(analyses[-10:])]

    return render_template("analytics/index.html",
        stats=dict(total=n,avg_score=avg_score,best_score=best_score,avg_ats=avg_ats),
        top_matched=top_matched, top_missing=top_missing,
        score_ranges=ranges, timeline=timeline)


@analytics_bp.route("/api/analytics-data")
@login_required
def api_data():
    analyses = AnalysisResult.query.filter_by(user_id=current_user.id).all()
    all_matched, all_missing = [], []
    for a in analyses:
        all_matched.extend(json.loads(a.matched_skills or "[]"))
        all_missing.extend(json.loads(a.missing_skills or "[]"))
    tm = Counter(all_matched).most_common(8)
    ts = Counter(all_missing).most_common(8)
    return jsonify({
        "matched": {"labels":[x[0] for x in tm],"data":[x[1] for x in tm]},
        "missing": {"labels":[x[0] for x in ts],"data":[x[1] for x in ts]},
        "history": [{"date":a.created_at.strftime("%b %d"),"score":a.match_score}
                    for a in AnalysisResult.query.filter_by(user_id=current_user.id)
                                                  .order_by(AnalysisResult.created_at).limit(10)]
    })
