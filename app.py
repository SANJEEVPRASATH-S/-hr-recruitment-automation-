"""
app.py
-------
HR Recruitment Automation System -- main Flask application.

Routes:
    /                                   Dashboard (stats + recent activity)
    /candidates                         List candidates (search + filter)
    /candidates/add                     Add a new candidate
    /candidates/<id>                    Candidate detail page
    /candidates/<id>/edit               Edit candidate
    /candidates/<id>/delete             Delete candidate
    /candidates/<id>/generate-offer     Generate the offer letter PDF
    /candidates/<id>/offer-letter       Download the generated PDF
    /candidates/<id>/send-email         Send the recruitment email
"""

import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort

from config import Config
from database import init_db, log_activity
import models
from utils.validators import validate_candidate_form, VALID_STATUSES
from utils.pdf_generator import generate_offer_letter_pdf
from utils.email_service import send_offer_email

app = Flask(__name__)
app.config.from_object(Config)

# Ensure the database schema exists whether the app is started via
# `python app.py` (local dev) or a WSGI server like gunicorn (production).
init_db()


@app.context_processor
def inject_globals():
    return {"company_name": Config.COMPANY_NAME, "email_mode": Config.EMAIL_MODE}


# ---------- Dashboard ----------

@app.route("/")
def dashboard():
    stats = models.get_dashboard_stats()
    return render_template("dashboard.html", stats=stats)


# ---------- Candidate list / search / filter ----------

@app.route("/candidates")
def candidate_list():
    search = request.args.get("search", "")
    status_filter = request.args.get("status", "")
    role_filter = request.args.get("role", "")
    candidates = models.get_all_candidates(search, status_filter, role_filter)
    roles = models.get_distinct_roles()
    return render_template(
        "candidates_list.html",
        candidates=candidates,
        roles=roles,
        statuses=VALID_STATUSES,
        search=search,
        status_filter=status_filter,
        role_filter=role_filter,
    )


# ---------- Add candidate ----------

@app.route("/candidates/add", methods=["GET", "POST"])
def add_candidate():
    if request.method == "POST":
        errors = validate_candidate_form(request.form)
        if errors:
            return render_template("candidate_form.html", mode="add", errors=errors, form=request.form, statuses=VALID_STATUSES)

        models.create_candidate(
            request.form["full_name"].strip(),
            request.form["email"].strip(),
            request.form["phone"].strip(),
            request.form["job_role"].strip(),
            request.form["joining_date"].strip(),
            request.form["selection_status"].strip(),
        )
        flash("Candidate added successfully.", "success")
        return redirect(url_for("candidate_list"))

    return render_template("candidate_form.html", mode="add", errors={}, form={}, statuses=VALID_STATUSES)


# ---------- Edit candidate ----------

@app.route("/candidates/<int:candidate_id>/edit", methods=["GET", "POST"])
def edit_candidate(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate:
        abort(404)

    if request.method == "POST":
        errors = validate_candidate_form(request.form)
        if errors:
            return render_template("candidate_form.html", mode="edit", errors=errors, form=request.form, candidate_id=candidate_id, statuses=VALID_STATUSES)

        models.update_candidate(
            candidate_id,
            request.form["full_name"].strip(),
            request.form["email"].strip(),
            request.form["phone"].strip(),
            request.form["job_role"].strip(),
            request.form["joining_date"].strip(),
            request.form["selection_status"].strip(),
        )
        flash("Candidate updated successfully.", "success")
        return redirect(url_for("candidate_detail", candidate_id=candidate_id))

    return render_template("candidate_form.html", mode="edit", errors={}, form=dict(candidate), candidate_id=candidate_id, statuses=VALID_STATUSES)


# ---------- Candidate detail ----------

@app.route("/candidates/<int:candidate_id>")
def candidate_detail(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate:
        abort(404)
    return render_template("candidate_detail.html", candidate=candidate)


# ---------- Delete candidate ----------

@app.route("/candidates/<int:candidate_id>/delete", methods=["POST"])
def delete_candidate(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate:
        abort(404)
    if candidate["offer_letter_path"] and os.path.exists(candidate["offer_letter_path"]):
        os.remove(candidate["offer_letter_path"])
    models.delete_candidate(candidate_id)
    flash("Candidate deleted.", "success")
    return redirect(url_for("candidate_list"))


# ---------- Generate offer letter ----------

@app.route("/candidates/<int:candidate_id>/generate-offer", methods=["POST"])
def generate_offer(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate:
        abort(404)

    filepath = generate_offer_letter_pdf(
        candidate,
        Config.COMPANY_NAME,
        Config.COMPANY_ADDRESS,
        Config.HR_SIGNATORY_NAME,
        Config.HR_SIGNATORY_TITLE,
    )
    models.update_offer_letter_path(candidate_id, filepath)
    log_activity(candidate_id, "Offer Letter Generated", f"PDF generated for {candidate['full_name']}")
    flash("Offer letter generated successfully.", "success")
    return redirect(url_for("candidate_detail", candidate_id=candidate_id))


# ---------- Download offer letter ----------

@app.route("/candidates/<int:candidate_id>/offer-letter")
def download_offer(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate or not candidate["offer_letter_path"]:
        abort(404)
    return send_file(candidate["offer_letter_path"], as_attachment=True)


# ---------- Send email ----------

@app.route("/candidates/<int:candidate_id>/send-email", methods=["POST"])
def send_email_route(candidate_id):
    candidate = models.get_candidate_by_id(candidate_id)
    if not candidate:
        abort(404)

    if not candidate["offer_letter_path"] or not os.path.exists(candidate["offer_letter_path"]):
        flash("Please generate the offer letter before sending the email.", "danger")
        return redirect(url_for("candidate_detail", candidate_id=candidate_id))

    success, status_message = send_offer_email(candidate, candidate["offer_letter_path"], Config)
    models.update_email_status(candidate_id, status_message)
    log_activity(candidate_id, "Email Sent" if success else "Email Failed", status_message)

    if success:
        flash(f"Email {status_message.lower()} to {candidate['email']}.", "success")
    else:
        flash(f"Email failed: {status_message}", "danger")

    return redirect(url_for("candidate_detail", candidate_id=candidate_id))


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
