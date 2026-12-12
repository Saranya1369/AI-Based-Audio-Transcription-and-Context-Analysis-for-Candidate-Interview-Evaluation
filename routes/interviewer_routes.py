from flask import Blueprint, render_template, request, redirect, flash, session, url_for
from models.database_models import Interviewer, Candidate

interviewer_bp = Blueprint('interviewer', __name__)

@interviewer_bp.route("/add_interviewer")
def add_interviewer():
    return render_template("add_interviewer.html")

@interviewer_bp.route("/view_interviewers")
def view_interviewers():
    # Ensure table exists
    Interviewer.create_table()

    interviewers = Interviewer.get_all()
    return render_template("view_interviewers.html", interviewers=interviewers)

@interviewer_bp.route("/submit_interviewer", methods=["POST"])
def submit_interviewer():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    department = request.form.get("department", "").strip()
    experience = request.form.get("experience", "").strip()
    specialization = request.form.get("specialization", "").strip()

    if not name or not email:
        return render_template("add_interviewer.html", error="Name and email are required fields.")

    interviewer_id = Interviewer.create(name, email, department, experience, specialization)

    if interviewer_id:
        message = f"Interviewer '{name}' added successfully!"
        return render_template("add_interviewer.html", message=message)
    else:
        error = "Error adding interviewer. Email might already exist."
        return render_template("add_interviewer.html", error=error)

@interviewer_bp.route("/delete_interviewer/<int:interviewer_id>")
def delete_interviewer(interviewer_id):
    if Interviewer.delete(interviewer_id):
        return redirect("/view_interviewers")
    else:
        return "Error deleting interviewer"

@interviewer_bp.route("/toggle_interviewer_status/<int:interviewer_id>")
def toggle_interviewer_status(interviewer_id):
    # Get current status and toggle
    interviewers = Interviewer.get_all()
    current_status = None

    for interviewer in interviewers:
        if interviewer[0] == interviewer_id:
            current_status = interviewer[6]  # status is at index 6
            break

    if current_status:
        new_status = 'inactive' if current_status == 'active' else 'active'
        if Interviewer.update_status(interviewer_id, new_status):
            return redirect("/view_interviewers")

    return "Error updating interviewer status"


@interviewer_bp.route('/interviewer_dashboard/<int:interviewer_id>')
def interviewer_dashboard(interviewer_id):
    # Ensure table exists
    Interviewer.create_table()
    # Require session match
    if 'interviewer_id' not in session or session.get('interviewer_id') != interviewer_id:
        return redirect(url_for('main.interlogin'))

    interviewers = Interviewer.get_all()
    selected = None
    for iv in interviewers:
        if iv[0] == interviewer_id:
            selected = iv
            break

    if not selected:
        return "Interviewer not found", 404

    # interviewer tuple layout: (id, name, email, department, experience, specialization, status, password)
    interviewer_data = {
        'id': selected[0],
        'name': selected[1],
        'email': selected[2],
        'department': selected[3],
        'experience': selected[4],
        'specialization': selected[5],
        'status': selected[6]
    }

    # Candidate search (optional)
    search_query = request.args.get('search', '').strip()
    candidates = Candidate.get_all() or []

    if search_query:
        sq = search_query.lower()
        filtered = [c for c in candidates if sq in (c[1] or '').lower()]
    else:
        filtered = candidates

    return render_template('interviewer_dashboard.html', interviewer=interviewer_data, candidates=filtered, search_query=search_query)


@interviewer_bp.route('/interviewer_logout')
def interviewer_logout():
    session.pop('interviewer_id', None)
    session.pop('interviewer_name', None)
    return redirect(url_for('main.interlogin'))