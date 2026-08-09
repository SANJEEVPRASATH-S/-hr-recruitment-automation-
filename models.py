"""
models.py
----------
Data-access layer for candidates. All database reads/writes for the
'candidates' table go through these functions, keeping SQL out of the
route handlers in app.py.
"""

from database import get_db_connection, log_activity

VALID_STATUSES = ["Pending", "Selected", "Offer Sent", "Rejected", "Joined"]


def get_all_candidates(search="", status_filter="", role_filter=""):
    """Returns candidates, optionally filtered by name/email search, status, and role."""
    conn = get_db_connection()
    query = "SELECT * FROM candidates WHERE 1=1"
    params = []

    if search:
        query += " AND (full_name LIKE ? OR email LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like])

    if status_filter:
        query += " AND selection_status = ?"
        params.append(status_filter)

    if role_filter:
        query += " AND job_role = ?"
        params.append(role_filter)

    query += " ORDER BY created_at DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_candidate_by_id(candidate_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
    conn.close()
    return row


def get_distinct_roles():
    conn = get_db_connection()
    rows = conn.execute("SELECT DISTINCT job_role FROM candidates ORDER BY job_role").fetchall()
    conn.close()
    return [r["job_role"] for r in rows]


def create_candidate(full_name, email, phone, job_role, joining_date, selection_status="Pending"):
    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO candidates (full_name, email, phone, job_role, joining_date, selection_status)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (full_name, email, phone, job_role, joining_date, selection_status),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    log_activity(new_id, "Candidate Added", f"{full_name} added as {job_role}")
    return new_id


def update_candidate(candidate_id, full_name, email, phone, job_role, joining_date, selection_status):
    conn = get_db_connection()
    conn.execute(
        """UPDATE candidates
           SET full_name = ?, email = ?, phone = ?, job_role = ?, joining_date = ?,
               selection_status = ?, updated_at = datetime('now')
           WHERE id = ?""",
        (full_name, email, phone, job_role, joining_date, selection_status, candidate_id),
    )
    conn.commit()
    conn.close()
    log_activity(candidate_id, "Candidate Updated", f"{full_name}'s details were updated")


def delete_candidate(candidate_id):
    conn = get_db_connection()
    candidate = conn.execute("SELECT full_name FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
    conn.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()
    if candidate:
        log_activity(None, "Candidate Deleted", f"{candidate['full_name']} was removed")


def update_offer_letter_path(candidate_id, path):
    conn = get_db_connection()
    conn.execute(
        "UPDATE candidates SET offer_letter_path = ?, updated_at = datetime('now') WHERE id = ?",
        (path, candidate_id),
    )
    conn.commit()
    conn.close()


def update_email_status(candidate_id, status):
    conn = get_db_connection()
    conn.execute(
        "UPDATE candidates SET email_status = ?, email_sent_at = datetime('now'), updated_at = datetime('now') WHERE id = ?",
        (status, candidate_id),
    )
    conn.commit()
    conn.close()


def get_dashboard_stats():
    conn = get_db_connection()
    total = conn.execute("SELECT COUNT(*) c FROM candidates").fetchone()["c"]
    offers_generated = conn.execute("SELECT COUNT(*) c FROM candidates WHERE offer_letter_path IS NOT NULL").fetchone()["c"]
    emails_sent = conn.execute("SELECT COUNT(*) c FROM candidates WHERE email_status LIKE 'Sent%'").fetchone()["c"]
    emails_failed = conn.execute("SELECT COUNT(*) c FROM candidates WHERE email_status = 'Failed'").fetchone()["c"]
    by_status = conn.execute(
        "SELECT selection_status, COUNT(*) c FROM candidates GROUP BY selection_status"
    ).fetchall()
    recent_activity = conn.execute(
        "SELECT * FROM activity_log ORDER BY created_at DESC LIMIT 8"
    ).fetchall()
    conn.close()
    return {
        "total": total,
        "offers_generated": offers_generated,
        "emails_sent": emails_sent,
        "emails_failed": emails_failed,
        "by_status": {r["selection_status"]: r["c"] for r in by_status},
        "recent_activity": recent_activity,
    }
