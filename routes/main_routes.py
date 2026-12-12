from flask import Blueprint, render_template, request, redirect, send_file, session
from models.database_models import Admin, Interviewer
import os

main_bp = Blueprint('main', __name__)

@main_bp.route("/")
def home():
    return render_template("home.html")

@main_bp.route("/adminlogin")
def adminlogin():
    return render_template("adminlogin.html")

@main_bp.route("/interlogin")
def interlogin():
    return render_template("interlogin.html")


@main_bp.route("/intersubmit", methods=["POST"])
def intersubmit():
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    interviewer = Interviewer.authenticate(email, password)

    if interviewer:
        # Successful login — set session and redirect to the interviewer's dashboard
        interviewer_id = interviewer[0]
        session['interviewer_id'] = interviewer_id
        session['interviewer_name'] = interviewer[1]
        return redirect(f"/interviewer_dashboard/{interviewer_id}")
    else:
        return render_template("interlogin.html", error="Invalid username or password")

@main_bp.route("/submit", methods=["POST"])
def login():
    user = request.form["user"]
    password = request.form["password"]

    admin_data = Admin.authenticate(user, password)

    if admin_data:
        using = admin_data[0]  # adminnme is the first column
        session['admin_name'] = using  # Store admin name in session
        return render_template("admindash.html", using=using)
    else:
        return "Email or Password is incorrect"

@main_bp.route("/admindash")
def dashboard():
    using = session.get('admin_name', '')  # Get admin name from session
    return render_template("admindash.html", using=using)