"""
Peerlytix - Route Controllers
This file contains all the endpoint definitions for the Peerlytix web application,
handling user authentication, OTP verification, quiz submissions, and administrative tasks.
"""
from flask import render_template, request, jsonify, session, redirect, url_for, send_file
import db
import random
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
import io
import os

# --- EMAIL CONFIGURATION ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email@gmail.com"  # Change this
SENDER_PASSWORD = "your_app_password" # Change this to an App Password

def send_security_alert(ip, attempted_url):
    msg = MIMEText(f"Security Alert!\n\nUnauthorized access attempt detected.\nIP: {ip}\nTime: {datetime.now()}\nURL: {attempted_url}")
    msg['Subject'] = "Security Alert: Unauthorized Admin Access"
    msg['From'] = SENDER_EMAIL
    msg['To'] = SENDER_EMAIL # Send alert to self
    
    try:
        if SENDER_EMAIL != "your_email@gmail.com":
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(msg)
                print(f"Alert sent to {SENDER_EMAIL}")
    except Exception as e:
        print(f"Failed to send alert: {e}")
    print(f"SECURITY ALERT [MOCK]: IP={ip}, URL={attempted_url}")

def register_routes(app):
    app.secret_key = 'super_secret_key' # Required for session

    @app.route("/")
    def login():
        """Renders the main landing/login selection page."""
        return render_template("login.html")

    @app.route("/verify")
    def verify():
        role = request.args.get("role")
        return render_template("age-verification.html", role=role)

    @app.route("/api/send-otp", methods=["POST"])
    def api_send_otp():
        data = request.get_json()
        email = data.get("email")
        if not email:
            return jsonify({"success": False, "message": "Email is required"}), 400
        
        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        session['otp'] = otp
        session['otp_email'] = email
        session['otp_time'] = datetime.now().timestamp()
        
        # Try to send email
        msg = MIMEText(f"Your Peerlytix Verification Code is: {otp}\n\nThis code will expire in 60 seconds.")
        msg['Subject'] = "Peerlytix OTP Verification"
        msg['From'] = SENDER_EMAIL
        msg['To'] = email
        
        sent_successfully = False
        error_msg = ""
        
        try:
            if SENDER_EMAIL != "your_email@gmail.com":
                with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                    server.starttls()
                    server.login(SENDER_EMAIL, SENDER_PASSWORD)
                    server.send_message(msg)
                    sent_successfully = True
            else:
                error_msg = "SMTP settings not configured."
        except Exception as e:
            error_msg = str(e)
            print(f"Email Send Error: {e}")

        # For Development: If email fails, we still return success but log the OTP
        # In production, you'd return False if the email actually fails.
        # But here, we allow the user to see the OTP in console or just proceed if they haven't set up SMTP yet.
        print(f"\n[OTP DEBUG] Email: {email} | Code: {otp}\n")
        
        if sent_successfully:
            return jsonify({"success": True, "message": "OTP sent successfully"})
        else:
            # Return success but mention "Simulation Mode" if not configured
            return jsonify({
                "success": True, 
                "message": "OTP Simulation Mode: Check server console", 
                "debug_otp": otp if SENDER_EMAIL == "your_email@gmail.com" else None
            })

    @app.route("/api/verify-otp", methods=["POST"])
    def api_verify_otp():
        data = request.get_json()
        entered_otp = data.get("otp")
        
        stored_otp = session.get('otp')
        otp_time = session.get('otp_time')
        
        if not stored_otp or not otp_time:
            return jsonify({"success": False, "message": "No OTP found. Please send again."})
            
        # Check expiry (60 seconds)
        if datetime.now().timestamp() - otp_time > 60:
            session.pop('otp', None)
            return jsonify({"success": False, "message": "OTP expired. Please resend."})
            
        if entered_otp == stored_otp:
            session['otp_verified'] = True
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "Invalid OTP code"})

    @app.route("/save_user", methods=["POST"])
    def save_user():
        data = request.get_json()
        username = data.get("username")
        fname = data.get("fname")
        lname = data.get("lname")
        age = data.get("age")
        raw_gender = data.get("gender", "")
        # Standardize gender: Male, Female, Other
        gender = raw_gender.title() if raw_gender else "Other"
        if gender not in ["Male", "Female", "Other"]:
            gender = "Other"
        mobile = data.get("mobile")
        email = data.get("email")
        password = data.get("password")
        role = data.get("role")
        
        try:
             if role == 'child' and (not age or int(age) < 8):
                 return jsonify({"success": False, "message": "Minimum age for child is 8"}), 400
        except ValueError:
             return jsonify({"success": False, "message": "Invalid age provided"}), 400
            
        success, message = db.save_user(username, fname, lname, age, gender, mobile, email, password, role)
        if success:
            session['user_username'] = username
            session['user_fullname'] = f"{fname} {lname}".strip()
            session['user_role'] = role
        return jsonify({"success": success, "message": message})

    @app.route("/login_user", methods=["POST"])
    def login_user():
        """Handles user login via credentials (username/email and password)."""
        data = request.get_json()
        identifier = data.get("userId") # Can be email or username
        password = data.get("password")
        
        success, result = db.verify_user(identifier, password)
        if success:
             # Store in session for result page
             session['user_username'] = result['username']
             session['user_fullname'] = f"{result['fname']} {result['lname']}".strip()
             session['user_role'] = result['role']
             return jsonify({"success": True, "role": result['role'], "name": session['user_fullname']})
        else:
             return jsonify({"success": False, "message": result})



    @app.route("/submit_result", methods=["POST"])
    def submit_result():
        """Calculates quiz score, determines rating, and saves results to the database."""
        # DYNAMIC FETCH: Prioritize logged-in user from DB
        username = session.get('user_username')
        if username:
            user_data = db.get_user_by_username(username)
            if user_data:
                name = f"{user_data['fname']} {user_data['lname']}".strip()
                role = user_data['role']
            else:
                name = request.form.get("name", "Guest")
                role = request.form.get("role", "General")
        else:
            name = request.form.get("name", "Guest")
            role = request.form.get("role", "General")
        
        # Standardize Role for display (Child, Teen, Adult, AdultPlus)
        if role.lower() == 'adultplus':
            display_role = 'AdultPlus'
        else:
            display_role = role.title()

        peertype = request.form.get("peertype", "General") # Default if missing
        score_val = request.form.get("score")
        rating = request.form.get("rating")
        
        try:
            score = int(float(score_val))
        except:
            score = 0

        # Quote Logic
        quote = "Every expert was once a beginner."
        if score >= 80:
            quote = "Confidence is your superpower."
        elif score >= 60:
            quote = "You’re growing stronger every day."
        elif score >= 40:
            quote = "Small steps build big confidence."
        
        # Save to DB
        db.save_result(name, peertype, role, score, rating)
        
        return render_template("result.html", name=name, peertype=peertype, role=display_role, score=score, rating=rating, quote=quote)

    @app.route("/submit_feedback", methods=["POST"])
    def submit_feedback():
        data = request.get_json()
        name = data.get("name")
        peertype = data.get("peertype")
        role = data.get("role")
        feedback = data.get("feedback")
        
        # We might want to link this to the result later, currently saving separately
        if db.save_feedback(name, peertype, role, feedback):
             return jsonify({"success": True})
        else:
             return jsonify({"success": False, "message": "Error saving feedback"}), 500
        
        if db.save_feedback(name, peertype, role, feedback):
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "Error saving feedback"}), 500

    @app.route("/child")
    def child():
        return render_template("child.html")

    @app.route("/teen")
    def teen():
        return render_template("teen.html")

    @app.route("/adult")
    def adult():
        return render_template("adult.html")

    @app.route("/adultplus")
    def adultplus():
        return render_template("adultplus.html")

    @app.route("/admin")
    def admin_page():
        return render_template("admin_login.html")

    @app.route("/faq.html")
    def faq():
        return render_template("faq.html")

    @app.route("/help.html")
    def help_page():
        return render_template("help.html")

    @app.route("/about.html")
    def about():
        return render_template("about.html")

    @app.route("/contact.html")
    def contact():
        return render_template("contact.html")

    @app.route("/admin/login", methods=["POST"])
    def admin_login():
        data = request.get_json()
        name = data.get("name")
        username = data.get("username")
        password = data.get("password")
        
        # Database check
        success, result = db.verify_admin(username, password, name)
        if success:
            session['admin_logged_in'] = True
            return jsonify({"success": True, "name": result['name']})
        else:
            return jsonify({"success": False, "message": "Invalid admin credentials"})
            
    @app.route("/admin/dashboard")
    def admin_dashboard():
        if not session.get('admin_logged_in'):
             send_security_alert(request.remote_addr, request.url)
             return "Access Denied. Security Alert Sent.", 403

        try:
            stats, users = db.get_dashboard_data()
            return render_template("admin.html", stats=stats, users=users)
        except Exception as e:
            return f"Error loading dashboard: {str(e)}", 500

    @app.route("/admin/delete_user/<int:user_id>", methods=["DELETE"])
    def delete_user(user_id):
        if not session.get('admin_logged_in'):
             return jsonify({"success": False, "message": "Unauthorized"}), 403
             
        success = db.delete_user(user_id)
        if success:
            return jsonify({"success": True})
        else:
            return jsonify({"success": False, "message": "Failed to delete user"}), 500
            


    @app.route("/activity")
    def activity():
        return render_template("activity.html")
