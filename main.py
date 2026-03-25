"""
Email Sender Automation
-----------------------
Sends personalized internship application emails with resume attachment
to HR contacts loaded from a CSV file.

Setup:
    pip install pandas
    Set env var: EMAIL_APP_PASSWORD=your_gmail_app_password
    CSV format: hr.csv must have a column named 'hr' with email addresses
"""

import smtplib
import logging
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
load_dotenv()   # Load environment variables from .env file




import pandas as pd


# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("email_log.txt"),
    ],
)
log = logging.getLogger(__name__)


# ── Config ─────────────────────────────────────────────────────────────────────
SENDER_EMAIL   = "ayushjivani2201@gmail.com"
APP_PASSWORD   = os.getenv("EMAIL_APP_PASSWORD")   # never hard-code passwords
RESUME_PATH    = "D:\Resume\Aayush_Jivani_F26.pdf"
HR_CSV_PATH    = "hr.csv"
HR_COLUMN      = "hr"
SMTP_HOST      = "smtp.gmail.com"
SMTP_PORT      = 587
DRY_RUN        = False   # Set True to preview without actually sending


# ── Email content ──────────────────────────────────────────────────────────────
SUBJECT = "Regarding AI/ML & Full Stack Internship Application"

# HTML body — supports bold text and clickable links
BODY_HTML = """\
<html>
<body style="font-family: Arial, sans-serif; font-size: 15px; color: #1a1a1a; line-height: 1.75; max-width: 680px;">

  <p>Dear Hiring Manager,</p>

  <p>I hope you are doing well.</p>

  <p>
    I am writing to express my interest in <strong>AI/ML and Full Stack development
    opportunities</strong> at your organization. I am currently pursuing an
    <strong>M.Tech at SVNIT</strong> and enjoy building end-to-end systems that
    combine intelligent backends with user-focused applications.
  </p>

  <p>
    <strong>On the AI/ML side</strong>, I have built <strong>EduMind</strong> — a
    scalable AI learning platform using <strong>Retrieval-Augmented Generation (RAG)</strong>
    and asynchronous LLM processing. I have also worked on projects such as
    <strong>phishing website detection</strong> using machine learning and an
    <strong>OCR-based document processing system</strong>.
  </p>

  <p>
    <strong>On the Full Stack side</strong>, I have developed production-ready applications
    using <strong>React</strong> with <strong>FastAPI and Node.js</strong> backends.
    I have experience with <strong>REST APIs</strong>, <strong>SQL and MongoDB</strong>
    databases, <strong>Docker</strong>, basics of <strong>AWS deployment</strong>, and
    <strong>CI/CD pipelines</strong>.
  </p>

  <p>
    I particularly enjoy integrating AI capabilities into full-stack products to build
    scalable and user-friendly solutions.
  </p>

  <p>
    Please find my resume attached. I would be grateful if you could consider my application
    for any current or upcoming <strong>internship opportunities</strong>.
  </p>

  <p>Thank you for your time and consideration.</p>

  <br>
  <p style="margin:0;"><strong>Kind regards,</strong></p>
  <p style="margin:4px 0 0 0; font-size:16px;"><strong>Aayush Jivani</strong></p>
  <p style="margin:4px 0 0 0; color:#444;">+91 8128498098</p>
  <p style="margin:2px 0 0 0;">
    <a href="mailto:ayushjivani2201@gmail.com" style="color:#1a73e8; text-decoration:none;">
      ayushjivani2201@gmail.com
    </a>
  </p>
  <p style="margin:2px 0 0 0;">
    <a href="https://www.linkedin.com/in/aayush-jivani-a98972233/" style="color:#0077b5; text-decoration:none;">
      &#128100; LinkedIn
    </a>
  </p>
  <p style="margin:2px 0 0 0;">
    <a href="https://github.com/Aayush2302" style="color:#24292e; text-decoration:none;">
      &#128196; GitHub
    </a>
  </p>

</body>
</html>
"""


# ── Helpers ────────────────────────────────────────────────────────────────────

def load_hr_emails(csv_path: str, column: str) -> list[str]:
    """Load and validate HR email addresses from a CSV file."""
    df = pd.read_csv(csv_path)
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in {csv_path}. "
                         f"Available columns: {list(df.columns)}")
    emails = df[column].dropna().str.strip().tolist()
    valid = [e for e in emails if "@" in e and "." in e.split("@")[-1]]
    skipped = len(emails) - len(valid)
    if skipped:
        log.warning(f"Skipped {skipped} invalid/empty email(s).")
    log.info(f"Loaded {len(valid)} valid HR email(s) from '{csv_path}'.")
    return valid


def build_message(to_email: str, resume_path: str) -> MIMEMultipart:
    """Construct a MIME email with body text and PDF attachment."""
    msg = MIMEMultipart()
    msg["From"]    = SENDER_EMAIL
    msg["To"]      = to_email
    msg["Subject"] = SUBJECT

    # HTML body (renders bold, links, and styled signature)
    msg.attach(MIMEText(BODY_HTML, "html"))

    # PDF attachment
    with open(resume_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())

    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f"attachment; filename={os.path.basename(resume_path)}",
    )
    msg.attach(part)
    return msg


def send_emails(hr_emails: list[str]) -> None:
    """Open a single SMTP session and send to all recipients."""
    if not APP_PASSWORD:
        raise EnvironmentError(
            "App password not set. Export EMAIL_APP_PASSWORD as an environment variable."
        )
    if not os.path.isfile(RESUME_PATH):
        raise FileNotFoundError(f"Resume not found at: {RESUME_PATH}")

    sent, failed = 0, 0

    if DRY_RUN:
        log.info("DRY RUN — no emails will be sent.")
        for email in hr_emails:
            log.info(f"  [DRY RUN] Would send to: {email}")
        return

    # Reuse one SMTP connection for all recipients (efficient)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        log.info("SMTP login successful.")

        for email in hr_emails:
            try:
                msg = build_message(email, RESUME_PATH)
                server.sendmail(SENDER_EMAIL, email, msg.as_string())
                log.info(f"✓ Sent to: {email}")
                sent += 1
            except smtplib.SMTPRecipientsRefused:
                log.error(f"✗ Recipient refused: {email}")
                failed += 1
            except Exception as exc:
                log.error(f"✗ Failed for {email}: {exc}")
                failed += 1

    log.info(f"\nDone. Sent: {sent} | Failed: {failed}")


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    hr_emails = load_hr_emails(HR_CSV_PATH, HR_COLUMN)
    if not hr_emails:
        log.error("No valid emails found. Exiting.")
    else:
        send_emails(hr_emails)