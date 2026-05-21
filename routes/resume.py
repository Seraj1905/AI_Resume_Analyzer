import os
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, Resume, Skill, Recommendation
from ai_modules.resume_analyzer import extract_text, extract_skills, calculate_ats_score
from ai_modules.job_recommender import recommend_jobs

# ReportLab Imports for PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

resume_bp = Blueprint('resume', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@resume_bp.route('/resume/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'resume' not in request.files:
            flash('No file part in the request.', 'danger')
            return redirect(request.url)
            
        file = request.files['resume']
        
        if file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            
            # Ensure upload folder exists
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{current_user.id}_{filename}")
            file.save(file_path)
            
            try:
                # 1. Parse Resume Text
                resume_text = extract_text(file_path)
                
                if not resume_text or len(resume_text.strip()) < 20:
                    flash('Failed to extract meaningful text from resume. Ensure it is not an image-only PDF.', 'danger')
                    return redirect(request.url)
                
                # 2. Extract Skills
                skills_extracted = extract_skills(resume_text)
                
                # 3. Calculate ATS Score
                score, ats_details = calculate_ats_score(resume_text, skills_extracted)
                
                # 4. Generate Job Recommendations
                recs = recommend_jobs(resume_text, skills_extracted)
                
                # Save to database
                # Save Resume
                new_resume = Resume(
                    user_id=current_user.id,
                    filename=filename,
                    resume_text=resume_text,
                    score=score,
                    ats_details=ats_details
                )
                db.session.add(new_resume)
                db.session.flush()  # to get new_resume.id
                
                # Save Skills
                skills_str = ",".join(skills_extracted)
                new_skill = Skill(
                    user_id=current_user.id,
                    resume_id=new_resume.id,
                    extracted_skills=skills_str
                )
                db.session.add(new_skill)
                
                # Save Recommendations
                new_rec = Recommendation(
                    user_id=current_user.id,
                    resume_id=new_resume.id,
                    recommended_jobs=recs
                )
                db.session.add(new_rec)
                
                db.session.commit()
                flash('Resume successfully uploaded and analyzed!', 'success')
                return redirect(url_for('resume.analysis', resume_id=new_resume.id))
                
            except Exception as e:
                db.session.rollback()
                flash(f'An error occurred during analysis: {str(e)}', 'danger')
                return redirect(request.url)
        else:
            flash('Allowed file types are: .pdf, .docx', 'danger')
            
    return render_template('upload.html')

@resume_bp.route('/resume/analysis/<int:resume_id>')
@login_required
def analysis(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    if resume.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    skills_obj = Skill.query.filter_by(resume_id=resume.id).first()
    recs_obj = Recommendation.query.filter_by(resume_id=resume.id).first()
    
    skills_list = [s.strip() for s in skills_obj.extracted_skills.split(',')] if skills_obj and skills_obj.extracted_skills else []
    recommended_jobs = recs_obj.recommended_jobs if recs_obj else []
    
    return render_template(
        'analysis_result.html',
        resume=resume,
        skills_list=skills_list,
        recommended_jobs=recommended_jobs,
        details=resume.ats_details
    )

@resume_bp.route('/resume/export-pdf/<int:resume_id>')
@login_required
def export_pdf(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    if resume.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    skills_obj = Skill.query.filter_by(resume_id=resume.id).first()
    skills_list = [s.strip() for s in skills_obj.extracted_skills.split(',')] if skills_obj and skills_obj.extracted_skills else []
    details = resume.ats_details or {}
    
    # Create file-like buffer for PDF response
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    
    styles = getSampleStyleSheet()
    
    # Custom Styles for Futuristic ATS Report
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#4f46e5'),
        spaceAfter=15
    )
    section_style = ParagraphStyle(
        'SecTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=colors.HexColor('#1e1b4b'),
        spaceBefore=15,
        spaceAfter=8
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#374151'),
        leading=14,
        spaceAfter=8
    )
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=6
    )
    
    story = []
    
    # Header
    story.append(Paragraph("ATS Resume Analysis Report", title_style))
    story.append(Paragraph(f"<b>Candidate:</b> {current_user.name}", body_style))
    story.append(Paragraph(f"<b>Original File:</b> {resume.filename}", body_style))
    story.append(Paragraph(f"<b>Date:</b> {resume.uploaded_at.strftime('%Y-%b-%d %H:%M')}", body_style))
    story.append(Spacer(1, 15))
    
    # Scores Grid Table
    score_data = [
        [Paragraph("<b>Metric</b>", body_style), Paragraph("<b>Score achieved</b>", body_style), Paragraph("<b>Weight</b>", body_style)],
        ["Skill Match Index", f"{details.get('skills_score', 0)} / 35", "35%"],
        ["Structural Completeness", f"{details.get('structure_score', 0)} / 30", "30%"],
        ["Formatting & Length Index", f"{details.get('formatting_score', 0)} / 15", "15%"],
        ["Contact Details Compliance", f"{details.get('contact_score', 0)} / 20", "20%"],
        ["Overall ATS Compatibility Score", f"{resume.score} / 100", "100%"]
    ]
    t = Table(score_data, colWidths=[200, 150, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#111827')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#e0e7ff')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))
    
    # Skills Section
    story.append(Paragraph("Identified Skills", section_style))
    if skills_list:
        story.append(Paragraph(", ".join(skills_list), body_style))
    else:
        story.append(Paragraph("No matches found in standard skill database.", body_style))
        
    story.append(Spacer(1, 10))
    
    # Missing Skills Section
    missing = details.get('missing_skills', [])
    if missing:
        story.append(Paragraph("Recommended Skills to Add", section_style))
        story.append(Paragraph("Based on standard industry definitions, adding these will improve matching rates:", body_style))
        for m in missing:
            story.append(Paragraph(f"• {m}", bullet_style))
        story.append(Spacer(1, 10))
        
    # Structural Suggestions
    story.append(Paragraph("Actionable Suggestions for Improvement", section_style))
    suggestions = details.get('suggestions', [])
    if suggestions:
        for sug in suggestions:
            story.append(Paragraph(f"• {sug}", bullet_style))
    else:
        story.append(Paragraph("• Your resume adheres perfectly to standard formatting rules.", bullet_style))
        
    # Build document
    doc.build(story)
    
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"ATS_Report_{resume.filename.rsplit('.', 1)[0]}.pdf",
        mimetype='application/pdf'
    )
