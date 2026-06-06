from datetime import datetime
from flask_login import UserMixin
from extensions import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name     = db.Column(db.String(150))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime)

    resumes          = db.relationship('Resume',          backref='user', lazy=True, cascade='all,delete-orphan')
    job_descriptions = db.relationship('JobDescription',  backref='user', lazy=True, cascade='all,delete-orphan')
    analysis_results = db.relationship('AnalysisResult',  backref='user', lazy=True, cascade='all,delete-orphan')


class Resume(db.Model):
    __tablename__      = 'resumes'
    id                 = db.Column(db.Integer, primary_key=True)
    user_id            = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename           = db.Column(db.String(255), nullable=False)
    original_filename  = db.Column(db.String(255), nullable=False)
    extracted_text     = db.Column(db.Text)
    extracted_skills   = db.Column(db.Text)   # JSON
    ats_score          = db.Column(db.Float, default=0)
    word_count         = db.Column(db.Integer, default=0)
    sections_found     = db.Column(db.Text)   # JSON
    uploaded_at        = db.Column(db.DateTime, default=datetime.utcnow)
    analysis_results   = db.relationship('AnalysisResult', backref='resume', lazy=True)


class JobDescription(db.Model):
    __tablename__    = 'job_descriptions'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title            = db.Column(db.String(200), nullable=False)
    company          = db.Column(db.String(200))
    description      = db.Column(db.Text, nullable=False)
    required_skills  = db.Column(db.Text)   # JSON
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)
    analysis_results = db.relationship('AnalysisResult', backref='job', lazy=True)


class AnalysisResult(db.Model):
    __tablename__           = 'analysis_results'
    id                      = db.Column(db.Integer, primary_key=True)
    user_id                 = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resume_id               = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    job_id                  = db.Column(db.Integer, db.ForeignKey('job_descriptions.id'), nullable=False)
    match_score             = db.Column(db.Float, default=0)
    matched_skills          = db.Column(db.Text)   # JSON
    missing_skills          = db.Column(db.Text)   # JSON
    recommendations         = db.Column(db.Text)   # JSON
    skill_roadmap           = db.Column(db.Text)   # JSON
    ats_score               = db.Column(db.Float, default=0)
    improvement_suggestions = db.Column(db.Text)   # JSON
    created_at              = db.Column(db.DateTime, default=datetime.utcnow)


class Report(db.Model):
    __tablename__  = 'reports'
    id             = db.Column(db.Integer, primary_key=True)
    user_id        = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    analysis_id    = db.Column(db.Integer, db.ForeignKey('analysis_results.id'), nullable=False)
    filename       = db.Column(db.String(255))
    generated_at   = db.Column(db.DateTime, default=datetime.utcnow)
