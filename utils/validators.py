"""
utils/validators.py
----------------------
Simple, dependency-free validation for the candidate form.
Returns a dict of field -> error message for any invalid fields.
"""

import re
from datetime import datetime

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^[0-9+\-\s()]{7,20}$")

VALID_STATUSES = ["Pending", "Selected", "Offer Sent", "Rejected", "Joined"]


def validate_candidate_form(form):
    errors = {}

    full_name = form.get("full_name", "").strip()
    email = form.get("email", "").strip()
    phone = form.get("phone", "").strip()
    job_role = form.get("job_role", "").strip()
    joining_date = form.get("joining_date", "").strip()
    selection_status = form.get("selection_status", "").strip()

    if not full_name:
        errors["full_name"] = "Full name is required."
    elif len(full_name) < 2:
        errors["full_name"] = "Full name must be at least 2 characters."

    if not email:
        errors["email"] = "Email is required."
    elif not EMAIL_REGEX.match(email):
        errors["email"] = "Enter a valid email address."

    if not phone:
        errors["phone"] = "Phone number is required."
    elif not PHONE_REGEX.match(phone):
        errors["phone"] = "Enter a valid phone number."

    if not job_role:
        errors["job_role"] = "Job role is required."

    if not joining_date:
        errors["joining_date"] = "Joining date is required."
    else:
        try:
            datetime.strptime(joining_date, "%Y-%m-%d")
        except ValueError:
            errors["joining_date"] = "Enter a valid date."

    if selection_status not in VALID_STATUSES:
        errors["selection_status"] = "Select a valid status."

    return errors
