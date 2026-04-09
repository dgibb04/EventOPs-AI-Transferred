import os
import sys
from dotenv import load_dotenv

# Ensure the project root is in the python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Load env vars before importing config
load_dotenv()

from src.integrations.resend_email import send_schedule_emails
from src.config import RESEND_API_KEY

class MockEventState:
    """Mock EventState object to simulate what the app generates."""
    def __init__(self, title):
        self.workshop_title = title

def main():
    if not RESEND_API_KEY:
        print("❌ Error: RESEND_API_KEY not found in environment variables.")
        print("Please set it in your .env file.")
        sys.exit(1)
        
    print(f"✅ Found RESEND_API_KEY starting with '{RESEND_API_KEY[:8]}...'")
    
    # Mock Data to simulate a generated workshop
    event_state = MockEventState("Advanced AI Agent Workshop")
    checklist = {
        "day_of_runsheet": [
            {"time": "09:00 AM", "module": "Welcome & Environment Setup", "type": "Admin"},
            {"time": "09:30 AM", "module": "Introduction to Resend API", "type": "Lecture"},
            {"time": "11:00 AM", "module": "Building the Integration", "type": "Lab"},
            {"time": "12:00 PM", "module": "Lunch Break", "type": "Break"},
            {"time": "01:00 PM", "module": "Wrap-up & Q&A", "type": "Discussion"}
        ]
    }
    github_url = "https://github.com/example-user/advanced-ai-agent-workshop"
    
    # Get target email from user
    print("\nEnter an email address to send the test schedule to:")
    target_email = input("> ").strip()
    
    if not target_email:
        print("No email provided. Exiting.")
        sys.exit(0)
        
    email_list = [target_email]
    
    print(f"\n📧 Sending test schedule email to {email_list}...")
    
    try:
        results = send_schedule_emails(
            email_list=email_list,
            event_state=event_state,
            checklist=checklist,
            github_url=github_url
        )
        
        print("\n📊 Results:")
        print(f"  ✅ Success: {results['success']}")
        print(f"  ❌ Failed: {results['failed']}")
        
        if results['errors']:
            print("  ⚠️ Errors encountered:")
            for error in results['errors']:
                print(f"    - {error}")
                
        if results['success'] > 0:
            print("\n🎉 Check your inbox (or spam folder) for the test email!")
                
    except Exception as e:
        print(f"\n❌ Exception occurred while sending email: {e}")

if __name__ == '__main__':
    main()