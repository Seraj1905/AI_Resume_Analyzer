import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify, send_file
from flask_login import login_required, current_user
from models import db, Interview
from ai_modules.interview_ai import get_interview_session_questions, evaluate_answer

# ReportLab Imports for Interview PDF export
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

interview_bp = Blueprint('interview', __name__)

@interview_bp.route('/interview')
@login_required
def index():
    return render_template('interview.html')

@interview_bp.route('/interview/start', methods=['POST'])
@login_required
def start():
    interview_type = request.form.get('interview_type', 'General')
    
    # Retrieve 3 random questions for the selected type
    questions = get_interview_session_questions(interview_type, num_questions=3)
    
    # Store interview session details in user's Flask session
    session['interview_state'] = {
        'type': interview_type,
        'questions': questions,
        'current_index': 0,
        'responses': []
    }
    
    return redirect(url_for('interview.session_view'))

@interview_bp.route('/interview/session')
@login_required
def session_view():
    state = session.get('interview_state')
    if not state:
        flash('No active interview session. Please select a type to start.', 'warning')
        return redirect(url_for('interview.index'))
        
    current_index = state['current_index']
    questions = state['questions']
    
    if current_index >= len(questions):
        return redirect(url_for('interview.complete_session'))
        
    current_question = questions[current_index]
    
    return render_template(
        'interview_session.html',
        question=current_question,
        current_num=current_index + 1,
        total_num=len(questions),
        interview_type=state['type']
    )

@interview_bp.route('/interview/submit-answer', methods=['POST'])
@login_required
def submit_answer():
    state = session.get('interview_state')
    if not state:
        return jsonify({"error": "No active session found"}), 400
        
    user_answer = request.form.get('answer', '').strip()
    
    current_index = state['current_index']
    questions = state['questions']
    current_question = questions[current_index]
    
    # Evaluate current answer
    result = evaluate_answer(user_answer, current_question)
    
    # Record response
    state['responses'].append({
        'question': current_question['question'],
        'user_answer': user_answer,
        'model_answer': result['model_answer'],
        'scores': {
            'score': result['score'],
            'communication': result['communication'],
            'technical': result['technical'],
            'confidence': result['confidence']
        },
        'feedback': result['feedback']
    })
    
    # Increment question index
    state['current_index'] += 1
    session['interview_state'] = state  # save back to session
    
    # Check if complete
    if state['current_index'] >= len(questions):
        # Calculate Final Average Scores
        avg_score = int(sum(r['scores']['score'] for r in state['responses']) / len(questions))
        avg_tech = int(sum(r['scores']['technical'] for r in state['responses']) / len(questions))
        avg_comm = int(sum(r['scores']['communication'] for r in state['responses']) / len(questions))
        avg_conf = int(sum(r['scores']['confidence'] for r in state['responses']) / len(questions))
        
        # Save to database
        feedback_json = {
            'technical_score': avg_tech,
            'communication_score': avg_comm,
            'confidence_score': avg_conf,
            'details': state['responses']
        }
        
        new_interview = Interview(
            user_id=current_user.id,
            interview_type=state['type'],
            score=avg_score,
            feedback=feedback_json
        )
        db.session.add(new_interview)
        db.session.commit()
        
        # Clear interview session states
        session.pop('interview_state', None)
        
        return jsonify({
            "complete": True,
            "redirect_url": url_for('interview.feedback_view', interview_id=new_interview.id)
        })
    else:
        # Load next question
        next_q = questions[state['current_index']]
        return jsonify({
            "complete": False,
            "next_question": next_q['question'],
            "next_num": state['current_index'] + 1
        })

@interview_bp.route('/interview/feedback/<int:interview_id>')
@login_required
def feedback_view(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    feedback_data = interview.feedback or {}
    details = feedback_data.get('details', [])
    
    return render_template(
        'feedback.html',
        interview=interview,
        feedback=feedback_data,
        details=details
    )

@interview_bp.route('/interview/export-pdf/<int:interview_id>')
@login_required
def export_pdf(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('dashboard.index'))
        
    feedback_data = interview.feedback or {}
    details = feedback_data.get('details', [])
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=colors.HexColor('#7c3aed'),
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
    
    story = []
    
    # Title Header
    story.append(Paragraph(f"Mock Interview Evaluation Report", title_style))
    story.append(Paragraph(f"<b>Candidate:</b> {current_user.name}", body_style))
    story.append(Paragraph(f"<b>Interview Focus:</b> {interview.interview_type}", body_style))
    story.append(Paragraph(f"<b>Date Completed:</b> {interview.created_at.strftime('%Y-%b-%d %H:%M')}", body_style))
    story.append(Spacer(1, 15))
    
    # Score Summary
    score_data = [
        [Paragraph("<b>Category</b>", body_style), Paragraph("<b>Rating %</b>", body_style)],
        ["Technical Competency", f"{feedback_data.get('technical_score', 0)}%"],
        ["Communication Delivery", f"{feedback_data.get('communication_score', 0)}%"],
        ["Confidence Index", f"{feedback_data.get('confidence_score', 0)}%"],
        ["Combined Score", f"{interview.score}%"]
    ]
    t = Table(score_data, colWidths=[250, 200])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#111827')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#f3e8ff')),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
    ]))
    story.append(t)
    story.append(Spacer(1, 20))
    
    # Detailed transcript list
    story.append(Paragraph("Question & Answer Breakdown", section_style))
    for idx, d in enumerate(details):
        story.append(Paragraph(f"<b>Q{idx+1}: {d.get('question')}</b>", body_style))
        story.append(Paragraph(f"<i>Your Answer:</i> {d.get('user_answer')}", body_style))
        story.append(Paragraph(f"<i>Evaluator Feedback:</i> {d.get('feedback')}", body_style))
        story.append(Paragraph(f"<i>Model Solution Summary:</i> {d.get('model_answer')}", body_style))
        story.append(Spacer(1, 10))
        
    doc.build(story)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"Interview_Feedback_{interview.id}.pdf",
        mimetype='application/pdf'
    )
