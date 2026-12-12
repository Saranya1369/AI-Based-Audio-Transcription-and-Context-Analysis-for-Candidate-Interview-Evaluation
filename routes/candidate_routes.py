from flask import Blueprint, render_template, request, redirect, send_file, flash, url_for
from models.database_models import Candidate
from services.ai_extraction import extract_candidate_info_autogen
from services.audio_processor import process_audio_file, save_transcript
from services.pdf_generator import generate_candidate_report
import os

candidate_bp = Blueprint('candidate', __name__)

@candidate_bp.route("/candidateadd")
def candidateadd():
    search_query = request.args.get('search', '').strip()
    mode = request.args.get('mode', '')

    # Ensure table exists
    Candidate.create_table()

    candidates = Candidate.get_all()

    # Filter by search query if provided
    if search_query:
        candidates = [cand for cand in candidates if search_query.lower() in cand[1].lower()]  # cand[1] is name

    return render_template("candidateadd.html", candidates=candidates, search_query=search_query, mode=mode)

@candidate_bp.route("/audioadd")
def audioadd():
    return render_template("audioadd.html")

@candidate_bp.route("/process_audio", methods=["POST"])
def process_audio():
    if 'audio' not in request.files:
        return "No file uploaded"
    file = request.files['audio']
    if file.filename == '':
        return "No file selected"

    # Save file
    uploads_dir = 'uploads'
    os.makedirs(uploads_dir, exist_ok=True)
    filepath = os.path.join(uploads_dir, file.filename)
    file.save(filepath)

    # Process audio
    transcript = process_audio_file(filepath)

    if transcript.startswith("Error"):
        name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation = "Error", "Error", "Error", "Error", "Error", "Error", "Error", "Error", "Error", "Error", "Error", "Error"
    else:
        # Use AI for extraction
        info = extract_candidate_info_autogen(transcript)
        name = info.get("name", "Unknown")
        place = info.get("place", "Unknown")
        experience = info.get("experience", "Unknown")
        communication = info.get("communication", "Error")
        technical = info.get("technical", "Error")
        education = info.get("education", "Not mentioned")
        skills = info.get("skills", "Not mentioned")
        projects = info.get("projects", "Not mentioned")
        strengths = info.get("strengths", "Not mentioned")
        weaknesses = info.get("weaknesses", "Not mentioned")
        overall_assessment = info.get("overall_assessment", "Not mentioned")
        recommendation = info.get("recommendation", "Not mentioned")

    # Save to DB
    # Save to DB

    candidate_id = Candidate.create(name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation)

    if candidate_id:
        # Save transcript
        save_transcript(candidate_id, transcript)

        # Generate report
        candidate_data = {
            "name": name, "place": place, "experience": experience,
            "communication": communication, "technical": technical,
            "education": education, "skills": skills, "projects": projects,
            "strengths": strengths, "weaknesses": weaknesses,
            "overall_assessment": overall_assessment, "recommendation": recommendation
        }
        report_path = generate_candidate_report(candidate_id, candidate_data, transcript)

        return render_template("audioadd.html",
                             message=f"Audio processed successfully. Candidate ID: {candidate_id}",
                             download_link=f"/download_report/{candidate_id}")
    else:
        return "Error saving candidate data"

@candidate_bp.route("/download_transcript/<int:candidate_id>")
def download_transcript(candidate_id):
    path = os.path.join('static', 'transcripts', f"transcript_{candidate_id}.txt")
    if os.path.exists(path):
        return send_file(path, as_attachment=True, download_name=f"transcript_{candidate_id}.txt")
    else:
        return "Transcript not found"

@candidate_bp.route("/download_report/<int:candidate_id>")
def download_report(candidate_id):
    path = os.path.join('static', 'reports', f"report_{candidate_id}.pdf")
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    else:
        return "Report not found"

@candidate_bp.route("/delete_candidate/<int:candidate_id>")
def delete_candidate(candidate_id):
    if Candidate.delete(candidate_id):
        # Delete associated files
        transcript_path = os.path.join('static', 'transcripts', f"transcript_{candidate_id}.txt")
        report_path = os.path.join('static', 'reports', f"report_{candidate_id}.pdf")

        if os.path.exists(transcript_path):
            os.remove(transcript_path)
        if os.path.exists(report_path):
            os.remove(report_path)

        return redirect(url_for('candidate.candidateadd', mode='delete'))
    else:
        return "Error deleting candidate"

@candidate_bp.route("/download_pdf/<int:candidate_id>")
def download_pdf(candidate_id):
    candidate = Candidate.get_by_id(candidate_id)
    if not candidate:
        flash("Candidate not found")
        return redirect(url_for('candidate.candidateadd'))
    
    # Prepare candidate_data dict
    candidate_data = {
        'name': candidate[1],
        'place': candidate[2],
        'experience': candidate[3],
        'communication': candidate[4],
        'technical': candidate[5],
        'education': candidate[6],
        'skills': candidate[7],
        'projects': candidate[8],
        'strengths': candidate[9],
        'weaknesses': candidate[10],
        'overall_assessment': candidate[11],
        'recommendation': candidate[12]
    }
    
    # Get transcript
    transcript_path = os.path.join('static', 'transcripts', f"transcript_{candidate_id}.txt")
    transcript = ""
    if os.path.exists(transcript_path):
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript = f.read()
    
    # Generate PDF
    pdf_path = generate_candidate_report(candidate_id, candidate_data, transcript)
    
    # Send file
    return send_file(pdf_path, as_attachment=True, download_name=f"candidate_report_{candidate_id}.pdf")