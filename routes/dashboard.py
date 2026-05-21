from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from models import Resume, Skill, Interview, Recommendation

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    # Fetch metrics
    latest_resume = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).first()
    latest_skills = Skill.query.filter_by(user_id=current_user.id).order_by(Skill.id.desc()).first()
    interviews = Interview.query.filter_by(user_id=current_user.id).order_by(Interview.created_at.desc()).all()
    latest_recs = Recommendation.query.filter_by(user_id=current_user.id).order_by(Recommendation.id.desc()).first()
    
    # Calculate stats
    resume_score = latest_resume.score if latest_resume else 0
    skills_list = [s.strip() for s in latest_skills.extracted_skills.split(',')] if latest_skills and latest_skills.extracted_skills else []
    
    avg_interview_score = 0
    if interviews:
        avg_interview_score = int(sum(i.score for i in interviews) / len(interviews))
        
    recent_activity = []
    
    # Assemble a combined activity log
    resumes_all = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).limit(3).all()
    for r in resumes_all:
        recent_activity.append({
            "type": "Resume Uploaded",
            "title": f"Analyzed {r.filename}",
            "description": f"Scored: {r.score}/100",
            "time": r.uploaded_at
        })
        
    for i in interviews[:3]:
        recent_activity.append({
            "type": "Mock Interview",
            "title": f"{i.interview_type} Session",
            "description": f"Performance Score: {i.score}%",
            "time": i.created_at
        })
        
    # Sort activity by time descending
    recent_activity = sorted(recent_activity, key=lambda x: x["time"], reverse=True)[:5]
    
    recommended_jobs = latest_recs.recommended_jobs if latest_recs else []
    
    return render_template(
        'dashboard.html',
        resume_score=resume_score,
        skills_list=skills_list,
        avg_interview_score=avg_interview_score,
        interview_count=len(interviews),
        recent_activity=recent_activity,
        recommended_jobs=recommended_jobs,
        latest_resume=latest_resume
    )

@dashboard_bp.route('/api/dashboard-charts')
@login_required
def charts_data():
    """API endpoint providing metrics for front-end charts (Chart.js)."""
    # 1. Resume Score Trend
    resumes_all = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.asc()).all()
    resume_labels = [r.uploaded_at.strftime('%b %d') for r in resumes_all]
    resume_scores = [r.score for r in resumes_all]
    
    # Fallback default charts data if empty
    if not resume_scores:
        resume_labels = ["No Data"]
        resume_scores = [0]
        
    # 2. Interview Performance Trend
    interviews_all = Interview.query.filter_by(user_id=current_user.id).order_by(Interview.created_at.asc()).all()
    interview_labels = [i.created_at.strftime('%b %d') for i in interviews_all]
    interview_scores = [i.score for i in interviews_all]
    
    if not interview_scores:
        interview_labels = ["No Data"]
        interview_scores = [0]
        
    # 3. Technical vs Communication vs Confidence (Radar representation for latest interview)
    latest_interview = Interview.query.filter_by(user_id=current_user.id).order_by(Interview.created_at.desc()).first()
    breakdown = [0, 0, 0]  # Tech, Comm, Conf
    if latest_interview and latest_interview.feedback:
        # feedback is saved as JSON
        fb = latest_interview.feedback
        breakdown = [
            fb.get('technical_score', 0),
            fb.get('communication_score', 0),
            fb.get('confidence_score', 0)
        ]
        
    return jsonify({
        "resume_trend": {
            "labels": resume_labels,
            "data": resume_scores
        },
        "interview_trend": {
            "labels": interview_labels,
            "data": interview_scores
        },
        "latest_interview_breakdown": {
            "labels": ["Technical Depth", "Communication", "Confidence"],
            "data": breakdown
        }
    })
