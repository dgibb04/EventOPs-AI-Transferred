"""Integration with Resend for sending email notifications."""

import os
import resend
from src.config import RESEND_API_KEY, RESEND_FROM_EMAIL
import logging

logger = logging.getLogger(__name__)

def is_resend_configured() -> bool:
    """Check if the Resend API key is available."""
    return bool(RESEND_API_KEY)

def generate_schedule_html(event_state, checklist: dict, github_url: str = None) -> str:
    """Generate HTML content for the email body."""
    title = event_state.workshop_title or "Upcoming Technical Workshop"
    
    html = f"<h2>{title} - Schedule</h2>"
    html += "<p>Hi there,</p>"
    html += f"<p>Here is the schedule for the upcoming <strong>{title}</strong> workshop:</p>"
    
    html += "<table border='1' cellpadding='10' cellspacing='0' style='border-collapse: collapse;'>"
    html += "<tr style='background-color: #f2f2f2;'><th>Time</th><th>Module</th><th>Type</th></tr>"
    
    if "day_of_runsheet" in checklist:
        for entry in checklist["day_of_runsheet"]:
            time_val = entry.get('time', '')
            module_val = entry.get('module', '')
            type_val = entry.get('type', '')
            html += f"<tr><td>{time_val}</td><td>{module_val}</td><td>{type_val}</td></tr>"
            
    html += "</table><br/>"
    
    if github_url:
        html += f"<p>You can access the workshop curriculum and materials here: <br/>"
        html += f"<a href='{github_url}'>{github_url}</a></p>"
        
    html += "<p>See you there!</p>"
    
    return html

def send_schedule_emails(email_list: list[str], event_state, checklist: dict, github_url: str = None) -> dict:
    """
    Send schedule emails to a list of recipients using the Resend API.
    Returns a summary of successes and failures.
    """
    if not is_resend_configured():
        raise ValueError("RESEND_API_KEY is not configured.")

    resend.api_key = RESEND_API_KEY
    html_content = generate_schedule_html(event_state, checklist, github_url)
    title = event_state.workshop_title or "Upcoming Technical Workshop"
    subject_line = f"Schedule and Materials: {title}"

    results = {
        "success": 0,
        "failed": 0,
        "errors": []
    }

    # Clean up email list (remove empty/invalid lines)
    cleaned_emails = [e.strip() for e in email_list if e.strip() and "@" in e]

    from_email = RESEND_FROM_EMAIL

    for email in cleaned_emails:
        try:
            params = {
                "from": from_email,
                "to": [email],
                "subject": subject_line,
                "html": html_content
            }
            resend.Emails.send(params)
            results["success"] += 1
        except Exception as e:
            logger.error(f"Failed to send email to {email}: {e}")
            results["failed"] += 1
            results["errors"].append(str(e))
            
    return results