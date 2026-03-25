import os
import os.path
import base64
from datetime import datetime, timedelta
import django

# 1. Setup Django environment so we can save directly to the database
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'erp_core.settings')
django.setup()

from apps.compliance.models import ComplianceRecord
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service():
    """Authenticates with Google and returns the Gmail service."""
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    # It is created automatically when the authorization flow completes the first time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # This looks for the credentials.json file you downloaded from Google Cloud
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def fetch_compliance_emails():
    """Fetches recent compliance-related emails and saves them to the Django DB."""
    print("Connecting to Gmail...")
    service = get_gmail_service()

    # Query: Look for emails with "GST" or "Approval" in the subject, received in the last 7 days
    query = "(subject:GST OR subject:Approval OR subject:Deadline) newer_than:7d"
    
    print(f"Searching for emails matching: {query}")
    results = service.users().messages().list(userId='me', q=query, maxResults=10).execute()
    messages = results.get('messages', [])

    if not messages:
        print('No new compliance emails found.')
        return

    print(f"Found {len(messages)} potential compliance emails. Processing...")
    
    for msg in messages:
        # Get the full email headers to extract the subject
        txt = service.users().messages().get(userId='me', id=msg['id'], format='full').execute()
        headers = txt['payload']['headers']
        
        subject = next((header['value'] for header in headers if header['name'] == 'Subject'), 'No Subject')
        
        # Check if we already logged this email to prevent duplicates
        if ComplianceRecord.objects.filter(email_subject=subject).exists():
            continue

        # Basic logic to categorize the email
        comp_type = 'OTHER'
        if 'GST' in subject.upper():
            comp_type = 'GST'
        elif 'APPROVAL' in subject.upper():
            comp_type = 'APPROVAL'
        
        # Set a default deadline 3 days from now.
        fake_deadline = datetime.now().date() + timedelta(days=3)

        # Save it to the Django database!
        new_record = ComplianceRecord.objects.create(
            email_subject=subject,
            compliance_type=comp_type,
            deadline=fake_deadline,
            status='PENDING'
        )
        print(f"--> Saved to Database: {comp_type} Alert - '{subject}'")

if __name__ == '__main__':
    fetch_compliance_emails()
    print("Sync complete!")