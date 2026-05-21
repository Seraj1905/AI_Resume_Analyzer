from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Resume, Interview

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
@login_required
def index():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    interviews = Interview.query.filter_by(user_id=current_user.id).order_by(Interview.created_at.desc()).all()
    
    return render_template(
        'profile.html',
        resumes=resumes,
        interviews=interviews
    )

@profile_bp.route('/profile/update', methods=['POST'])
@login_required
def update():
    name = request.form.get('name', '').strip()
    
    if not name:
        flash('Name cannot be empty.', 'danger')
        return redirect(url_for('profile.index'))
        
    try:
        user = User.query.get(current_user.id)
        user.name = name
        db.session.commit()
        flash('Profile updated successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {str(e)}', 'danger')
        
    return redirect(url_for('profile.index'))

@profile_bp.route('/profile/change-password', methods=['POST'])
@login_required
def change_password():
    current_pw = request.form.get('current_password', '')
    new_pw = request.form.get('new_password', '')
    confirm_pw = request.form.get('confirm_password', '')
    
    if not current_pw or not new_pw or not confirm_pw:
        flash('All password fields are required.', 'danger')
        return redirect(url_for('profile.index'))
        
    if new_pw != confirm_pw:
        flash('New passwords do not match.', 'danger')
        return redirect(url_for('profile.index'))
        
    if len(new_pw) < 6:
        flash('New password must be at least 6 characters long.', 'danger')
        return redirect(url_for('profile.index'))
        
    user = User.query.get(current_user.id)
    
    if not check_password_hash(user.password, current_pw):
        flash('Current password is incorrect.', 'danger')
        return redirect(url_for('profile.index'))
        
    try:
        user.password = generate_password_hash(new_pw, method='pbkdf2:sha256')
        db.session.commit()
        flash('Password changed successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred: {str(e)}', 'danger')
        
    return redirect(url_for('profile.index'))

@profile_bp.route('/profile/delete-resume/<int:resume_id>', methods=['POST'])
@login_required
def delete_resume(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    if resume.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('profile.index'))
        
    try:
        db.session.delete(resume)
        db.session.commit()
        flash('Resume record deleted.', 'info')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to delete resume: {str(e)}', 'danger')
        
    return redirect(url_for('profile.index'))

@profile_bp.route('/profile/delete-interview/<int:interview_id>', methods=['POST'])
@login_required
def delete_interview(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('profile.index'))
        
    try:
        db.session.delete(interview)
        db.session.commit()
        flash('Interview feedback record deleted.', 'info')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to delete interview: {str(e)}', 'danger')
        
    return redirect(url_for('profile.index'))
