import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch

def generate_candidate_report(candidate_id, candidate_data, transcript):
    """
    Generate a comprehensive PDF report for a candidate
    """
    filename = f"report_{candidate_id}.pdf"
    reports_dir = "static/reports"
    os.makedirs(reports_dir, exist_ok=True)
    filepath = os.path.join(reports_dir, filename)

    # Create PDF document
    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = styles['Heading1']
    title = Paragraph(f"Candidate Evaluation Report - ID: {candidate_id}", title_style)
    story.append(title)
    story.append(Spacer(1, 12))

    # Basic Information
    info_style = styles['Heading2']
    info_title = Paragraph("Basic Information", info_style)
    story.append(info_title)
    story.append(Spacer(1, 6))

    normal_style = styles['Normal']
    story.append(Paragraph(f"<b>Name:</b> {candidate_data.get('name', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Location:</b> {candidate_data.get('place', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Experience:</b> {candidate_data.get('experience', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Education:</b> {candidate_data.get('education', 'N/A')}", normal_style))
    story.append(Spacer(1, 12))

    # Skills and Projects
    skills_title = Paragraph("Technical Skills & Projects", info_style)
    story.append(skills_title)
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"<b>Skills:</b> {candidate_data.get('skills', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Projects:</b> {candidate_data.get('projects', 'N/A')}", normal_style))
    story.append(Spacer(1, 12))

    # Assessments
    assessment_title = Paragraph("Assessment Results", info_style)
    story.append(assessment_title)
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"<b>Communication Skills:</b> {candidate_data.get('communication', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Technical Skills:</b> {candidate_data.get('technical', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Strengths:</b> {candidate_data.get('strengths', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Areas for Improvement:</b> {candidate_data.get('weaknesses', 'N/A')}", normal_style))
    story.append(Spacer(1, 12))

    # Overall Assessment
    overall_title = Paragraph("Overall Assessment", info_style)
    story.append(overall_title)
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"<b>Assessment:</b> {candidate_data.get('overall_assessment', 'N/A')}", normal_style))
    story.append(Paragraph(f"<b>Recommendation:</b> {candidate_data.get('recommendation', 'N/A')}", normal_style))
    story.append(Spacer(1, 12))

    # Interview Transcript
    transcript_title = Paragraph("Interview Transcript", info_style)
    story.append(transcript_title)
    story.append(Spacer(1, 6))

    # Split transcript into paragraphs for better formatting
    transcript_lines = transcript.split('\n')
    for line in transcript_lines:
        if line.strip():
            story.append(Paragraph(line, normal_style))
            story.append(Spacer(1, 3))

    # Build PDF
    doc.build(story)
    return filepath

def generate_report_legacy(candidate_id, name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation, transcript):
    """
    Legacy PDF generation function for backward compatibility
    """
    filename = f"report_{candidate_id}.pdf"
    path = os.path.join('static', 'reports', filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    c = canvas.Canvas(path)
    c.drawString(100, 750, f"Candidate Report - ID: {candidate_id}")
    c.drawString(100, 730, f"Name: {name}")
    c.drawString(100, 710, f"Place: {place}")
    c.drawString(100, 690, f"Experience: {experience}")
    c.drawString(100, 670, f"Education: {education}")
    c.drawString(100, 650, f"Skills: {skills}")
    c.drawString(100, 630, f"Projects: {projects}")
    c.drawString(100, 610, f"Communication Skills: {communication}")
    c.drawString(100, 590, f"Technical Skills: {technical}")
    c.drawString(100, 570, f"Strengths: {strengths}")
    c.drawString(100, 550, f"Weaknesses: {weaknesses}")
    c.drawString(100, 530, f"Overall Assessment: {overall_assessment}")
    c.drawString(100, 510, f"Recommendation: {recommendation}")
    c.drawString(100, 480, "Transcript:")

    # Wrap text
    lines = transcript.split(' ')
    y = 460
    line = ""
    for word in lines:
        if len(line + word) < 80:
            line += word + " "
        else:
            c.drawString(100, y, line)
            y -= 20
            line = word + " "
    c.drawString(100, y, line)
    c.save()
    return path