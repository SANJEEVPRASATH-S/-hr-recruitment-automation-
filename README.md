# TalentFlow — HR Recruitment Automation System

A centralized recruitment automation system that eliminates the repetitive
manual work of preparing offer letters, composing emails, attaching
documents, and sending them one candidate at a time.

Built for the problem statement: **Email Automation** — automatically
managing candidate information, generating personalized documents, and
sending professional emails with the required attachments.

---

## 1. Technology Stack

Chosen deliberately to be **simple, reliable, and easy to explain**:

| Layer | Technology | Why |
|---|---|---|
| Backend | **Flask** (Python) | Minimal, readable, one language for the whole backend |
| Database | **SQLite** (via Python's built-in `sqlite3`) | Zero setup, a single file, no external DB server to install |
| PDF Generation | **ReportLab** | Pure-Python PDF generation, no system dependencies |
| Email | **smtplib** (Python standard library) | No paid email API needed, works with any SMTP provider |
| Frontend | **Jinja2 templates + hand-written CSS** | Server-rendered, no build step, no npm/webpack to explain |
| Config | **python-dotenv** | Loads secrets from a `.env` file, never hardcoded |

No ORM, no JavaScript framework, no external paid services — everything
runs from `pip install -r requirements.txt` and one Python command.

---

## 2. Project Structure

```
hr_recruitment_system/
├── app.py                     # Flask app & all routes
├── config.py                  # Loads settings from environment variables
├── database.py                # SQLite connection + schema (init_db)
├── models.py                  # All candidate CRUD + dashboard stats queries
├── seed.py                    # Populates sample candidate data
├── requirements.txt
├── .env.example                # Documented list of all env variables
├── .gitignore
├── Procfile                    # For cloud deployment (gunicorn)
├── utils/
│   ├── pdf_generator.py       # Builds the personalized offer letter PDF
│   ├── email_service.py       # Builds + sends the recruitment email
│   └── validators.py          # Form validation rules
├── templates/
│   ├── base.html               # Sidebar layout shared by all pages
│   ├── _helpers.html           # Status-pill Jinja macros
│   ├── dashboard.html
│   ├── candidates_list.html
│   ├── candidate_form.html     # Shared by Add + Edit
│   ├── candidate_detail.html
│   └── 404.html
├── static/
│   └── css/style.css
├── instance/
│   └── recruitment.db          # SQLite database (created automatically)
└── offer_letters/               # Generated PDF offer letters (created automatically)
```

---

## 3. Database Schema

```sql
CREATE TABLE candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    job_role TEXT NOT NULL,
    joining_date TEXT NOT NULL,
    selection_status TEXT NOT NULL DEFAULT 'Pending',   -- Pending / Selected / Offer Sent / Rejected / Joined
    offer_letter_path TEXT,                              -- path to generated PDF, NULL until generated
    email_status TEXT NOT NULL DEFAULT 'Not Sent',        -- Not Sent / Sent / Sent (Demo Mode) / Failed (...)
    email_sent_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE activity_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id INTEGER,
    action TEXT NOT NULL,
    details TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
);
```

The schema is created automatically the first time the app runs — no
manual migration step needed (see `database.init_db()`, called at app
startup in `app.py`).

---

## 4. Local Setup

**Requirements:** Python 3.10+

```bash
# 1. Move into the project folder
cd hr_recruitment_system

# 2. Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your local environment file
cp .env.example .env

# 5. Load sample candidate data (optional, recommended for your demo)
python seed.py

# 6. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser. That's it — the SQLite
database and `offer_letters/` folder are created automatically on first run.

---

## 5. Environment Variables

All configuration lives in `.env` (copy from `.env.example`). **Nothing
sensitive is hardcoded anywhere in the codebase.**

| Variable | Purpose | Required? |
|---|---|---|
| `SECRET_KEY` | Flask session security key | Yes |
| `COMPANY_NAME` / `COMPANY_ADDRESS` | Shown on the offer letter & emails | No (has defaults) |
| `HR_SIGNATORY_NAME` / `HR_SIGNATORY_TITLE` | Signature on the offer letter | No (has defaults) |
| `EMAIL_MODE` | `demo` or `live` (see section 6) | Yes |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS` | SMTP server settings | Only if `EMAIL_MODE=live` |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | SMTP login credentials | Only if `EMAIL_MODE=live` |
| `PORT` | Port the app runs on | No (defaults to 5000) |

---

## 6. Configuring Email Sending Securely

The app has **two email modes**, controlled entirely by `EMAIL_MODE` in `.env`:

### Demo Mode (default — no setup needed)
```
EMAIL_MODE=demo
```
No real email is sent. The app still generates the PDF, builds the full
personalized email content, and marks the candidate as **"Sent (Demo Mode)"**
in the dashboard — perfect for presenting without exposing real credentials.

### Live Mode (sends real emails)
```
EMAIL_MODE=live
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_16_character_app_password
```

For Gmail specifically:
1. Enable **2-Step Verification** on the Google account.
2. Generate an **App Password** at https://myaccount.google.com/apppasswords
3. Use that 16-character password as `MAIL_PASSWORD` — never your real
   account password.

Credentials are only ever read from environment variables via
`os.environ` in `config.py` — they are never committed to source
control (`.env` is listed in `.gitignore`).

---

## 7. Cloud Deployment

This app is a standard Flask app and deploys to any Python-friendly host.
Steps for **Render** (free tier, simplest option):

1. Push this project to a GitHub repository (`.env` is git-ignored, so
   secrets won't be pushed).
2. On [render.com](https://render.com) → **New Web Service** → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add the environment variables from `.env.example` under **Environment**
   in the Render dashboard (with your real values).
6. Deploy. Render provides an HTTPS URL automatically.

The same steps work on **Railway**, **Heroku**, or a **VPS** — the
`Procfile` (`web: gunicorn app:app`) is already included for platforms
that use it.

**Note on SQLite in production:** SQLite is great for a demo/college
project and small deployments. For a larger production system, swap
`database.py`'s connection string for Postgres/MySQL — the rest of the
codebase (`models.py`) only talks to the database through plain SQL, so
the change is isolated to one file.

---

## 8. Feature Explanations

| Requirement | Where it's implemented |
|---|---|
| HR dashboard | `templates/dashboard.html` — stats + status breakdown + activity feed |
| Add/edit/view/manage candidates | `app.py` routes `/candidates/add`, `/candidates/<id>/edit`, `/candidates/<id>` |
| Candidate fields (name, email, phone, role, joining date, status) | `database.py` schema, enforced in `utils/validators.py` |
| Select a candidate | Candidate list → "View" → candidate detail page |
| Generate personalized offer letter | `utils/pdf_generator.py`, triggered from candidate detail page |
| PDF generation | ReportLab builds a formatted PDF with letterhead, offer table, and signature |
| Personalized recruitment email | `utils/email_service.build_email_content()` — inserts name, role, company |
| Attach PDF to email | `utils/email_service.send_offer_email()` reads the generated PDF and attaches it |
| Send Email button | Candidate detail page → "Send Email" |
| Sent / Failed status | `email_status` column, shown as a colored pill everywhere the candidate appears |
| Clean dashboard UI | Custom CSS design system (`static/css/style.css`) — sidebar nav, cards, pills |
| Search & filter | `/candidates?search=...&status=...&role=...`, handled in `models.get_all_candidates()` |
| Form validation & error handling | `utils/validators.py` — required fields, email/phone format, date format |
| Database storage | SQLite (`instance/recruitment.db`) |
| Environment variables for secrets | `config.py` reads everything via `os.environ`, `.env` is git-ignored |
| Demo/test email mode | `EMAIL_MODE=demo` in `.env` |
| Easy to run locally | Single `python app.py` after `pip install` |
| Cloud-deployment ready | `gunicorn` + `Procfile`, config via env vars, no local-file assumptions |
| Sample data | `seed.py` — 6 realistic sample candidates |

---

## 9. Presentation Script (2–3 minutes)

> "Good morning. My project automates a real HR problem: recruitment
> teams manually prepare offer letters, write emails, attach documents,
> and send them one candidate at a time. As the number of applicants
> grows, this becomes slow and error-prone.
>
> I built **TalentFlow**, a centralized recruitment automation dashboard.
> [Show the dashboard] Here HR can see the whole candidate pipeline at a
> glance — total candidates, offer letters generated, and email delivery
> status, along with a live activity feed.
>
> [Go to Candidates] HR can add, edit, search, and filter candidates by
> status or role. Every candidate has the fields the process needs — name,
> email, phone, role, joining date, and selection status. [Show Add
> Candidate form] All input is validated — for example, it won't accept
> an invalid email or a missing field.
>
> [Open a candidate] This is where the automation happens. With one click,
> the system generates a fully personalized offer letter as a PDF —
> [show/download the PDF] — using the candidate's own name, role, and
> joining date, so nothing is typed manually.
>
> With a second click, it sends a professional recruitment email to the
> candidate with that PDF attached automatically, and immediately shows
> whether the email was Sent or Failed. Right now the app is running in
> **demo mode**, so I can show the full flow safely without exposing real
> email credentials — switching to live sending is one environment
> variable.
>
> Behind the scenes, it's a Flask and SQLite backend — deliberately
> simple so it's reliable and easy to explain — with ReportLab generating
> the PDFs and Python's built-in email library sending the messages. All
> credentials are stored in environment variables, never hardcoded, and
> the app is ready to deploy to the cloud as-is.
>
> This turns what used to be a manual, repetitive, error-prone process
> into a few clicks — saving HR time and letting them focus on hiring
> decisions instead of paperwork."

---

## 10. Likely Questions & Simple Answers

**Q: Why Flask and not Django or Node.js?**
A: Flask is minimal — I can explain every line. Django brings a lot of
built-in machinery (admin panel, ORM, migrations) I don't need for a
project this size, and Node would mean managing two languages
(JavaScript backend + Python for anything ML/PDF-related). Flask keeps
the whole backend in one simple, readable language.

**Q: Why SQLite instead of MySQL/PostgreSQL?**
A: SQLite needs zero setup — it's just a file — which makes the project
easy to run anywhere and easy to demo. Because all database access goes
through `models.py`, swapping to Postgres later only means changing the
connection logic in one file, not rewriting the app.

**Q: How do you keep email passwords safe?**
A: They're never in the code. They're read from environment variables
(`.env` file locally, or the hosting platform's environment settings in
production), and `.env` is excluded from version control via `.gitignore`.

**Q: What happens if the email fails to send?**
A: `email_service.send_offer_email()` wraps the SMTP call in a try/except.
On failure it returns a `Failed` status with the reason, which is stored
against the candidate and shown as a red "Failed" pill — HR can see
exactly which candidates still need a resend.

**Q: How does "Demo Mode" work, and why does it matter?**
A: When `EMAIL_MODE=demo`, the app skips the real SMTP connection
entirely and just marks the email as sent — so the full workflow can be
demonstrated (including PDF generation and status tracking) without
needing real, working email credentials in front of an audience.

**Q: How would this scale to hundreds of candidates?**
A: The generate/send actions work per-candidate, but the same functions
could be looped over a filtered candidate list (e.g., "send offers to
all Selected candidates") with minimal code change, since the PDF and
email logic are already isolated, reusable functions.

**Q: Is the offer letter template fixed, or can it change per role?**
A: The offer letter content is generated dynamically from the candidate's
actual data (name, role, joining date, etc.) inside `pdf_generator.py`,
so it's already personalized per candidate. The visual template itself
is centralized in one function, so changing the wording or layout for
all letters means editing one place.

**Q: What was the hardest part?**
A: Making sure the offer-letter generation and email-sending are decoupled
but connected correctly — the app won't let you send an email until a
PDF has been generated for that candidate, which mirrors the real HR
process and prevents sending an email with no attachment.

---

## 11. Sample Data

Run `python seed.py` to populate 6 sample candidates across all status
values (Pending, Selected, Offer Sent, Rejected, Joined) so the dashboard
and filters have realistic data to demo immediately.
