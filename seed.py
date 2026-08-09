"""
seed.py
--------
Populates the database with sample candidate data for demonstration
purposes. Safe to run multiple times -- it only seeds if the table is
currently empty.

Run:
    python seed.py
"""

from database import init_db, get_db_connection
import models

SAMPLE_CANDIDATES = [
    ("Arun Kumar", "arun.kumar.demo@example.com", "+91 98765 43210", "Software Engineer", "2026-08-25", "Selected"),
    ("Priya Sharma", "priya.sharma.demo@example.com", "+91 98450 11223", "Data Analyst", "2026-08-28", "Offer Sent"),
    ("Karthik Raja", "karthik.raja.demo@example.com", "+91 99876 54321", "UI/UX Designer", "2026-09-01", "Pending"),
    ("Sneha Reddy", "sneha.reddy.demo@example.com", "+91 90123 45678", "Backend Developer", "2026-08-22", "Joined"),
    ("Mohammed Irfan", "mohammed.irfan.demo@example.com", "+91 91234 56789", "QA Engineer", "2026-09-05", "Rejected"),
    ("Divya Menon", "divya.menon.demo@example.com", "+91 92345 67890", "Product Manager", "2026-09-10", "Selected"),
]


def seed():
    init_db()
    existing = models.get_all_candidates()
    if existing:
        print(f"Database already has {len(existing)} candidate(s). Skipping seed.")
        return

    for full_name, email, phone, job_role, joining_date, status in SAMPLE_CANDIDATES:
        models.create_candidate(full_name, email, phone, job_role, joining_date, status)

    print(f"Seeded {len(SAMPLE_CANDIDATES)} sample candidates.")


if __name__ == "__main__":
    seed()
