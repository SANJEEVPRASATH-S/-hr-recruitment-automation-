"""
config.py
----------
Loads all configuration from environment variables (via a local .env file
in development). No credentials are ever hardcoded here -- see .env.example
for the full list of variables this application expects.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    COMPANY_NAME = os.environ.get("COMPANY_NAME", "Bright Future Technologies")
    COMPANY_ADDRESS = os.environ.get("COMPANY_ADDRESS", "123 Business Park, Chennai, Tamil Nadu, India")
    HR_SIGNATORY_NAME = os.environ.get("HR_SIGNATORY_NAME", "Divya Rajan")
    HR_SIGNATORY_TITLE = os.environ.get("HR_SIGNATORY_TITLE", "HR Manager")

    # EMAIL_MODE: "demo" simulates sending without needing real credentials.
    # Set to "live" once MAIL_* variables below are configured with real values.
    EMAIL_MODE = os.environ.get("EMAIL_MODE", "demo").lower()

    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "True").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_SENDER_NAME = os.environ.get("MAIL_SENDER_NAME", "HR Recruitment Team")

    PORT = int(os.environ.get("PORT", 5000))
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
