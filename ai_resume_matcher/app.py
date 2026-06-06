"""AI Resume & Job Matcher — Application Factory"""
import os
from flask import Flask
from extensions import db, login_manager, bcrypt
from models import User


def create_app():
    app = Flask(__name__)

    # ── Config ────────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]                  = os.environ.get("SECRET_KEY", "change-me-in-prod-xK9#mQ2")
    app.config["SQLALCHEMY_DATABASE_URI"]     = os.environ.get("DATABASE_URL", "sqlite:///resume_matcher.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"]               = os.path.join(os.path.dirname(__file__), "static", "uploads")
    app.config["MAX_CONTENT_LENGTH"]          = 10 * 1024 * 1024   # 10 MB

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    login_manager.login_view         = "auth.login"
    login_manager.login_message      = "Please log in to continue."
    login_manager.login_message_category = "error"

    @login_manager.user_loader
    def load_user(uid):
        return User.query.get(int(uid))

    # ── Blueprints ────────────────────────────────────────────────────────────
    from routes.auth       import auth_bp
    from routes.dashboard  import dashboard_bp
    from routes.resume     import resume_bp
    from routes.jobs       import jobs_bp
    from routes.analytics  import analytics_bp
    from routes.reports    import reports_bp

    for bp in [auth_bp, dashboard_bp, resume_bp, jobs_bp, analytics_bp, reports_bp]:
        app.register_blueprint(bp)

    # ── DB init ───────────────────────────────────────────────────────────────
    import json as _json
    @app.template_filter('fromjson')
    def fromjson_filter(s):
        try: return _json.loads(s or '{}')
        except: return {}

    with app.app_context():
        db.create_all()

    return app


app = create_app()   # module-level for gunicorn

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
