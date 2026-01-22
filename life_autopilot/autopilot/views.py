from .agents import task_breakdown_agent, scheduler_agent
import os
from django.shortcuts import render, redirect
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
from email.mime.text import MIMEText
import base64

os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/gmail.send'
]
from google.oauth2.credentials import Credentials

from google.oauth2.credentials import Credentials

from google.oauth2.credentials import Credentials

def get_services(request):
    if 'credentials' not in request.session:
        raise Exception("User not authenticated with Google")

    creds = Credentials(**request.session['credentials'])

    calendar_service = build('calendar', 'v3', credentials=creds)
    gmail_service = build('gmail', 'v1', credentials=creds)

    return calendar_service, gmail_service

def create_calendar_events(calendar_service, schedule):
    for item in schedule:
        event = {
            'summary': item['title'],
            'start': {
                'dateTime': item['start'].isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
            'end': {
                'dateTime': item['end'].isoformat(),
                'timeZone': 'Asia/Kolkata',
            },
        }

        calendar_service.events().insert(
            calendarId='primary',
            body=event
        ).execute()

def send_email(gmail_service, to_email):
    message_text = "✅ Your AI Life Autopilot has scheduled your tasks successfully!"

    message = MIMEText(message_text)
    message['to'] = to_email
    message['subject'] = "AI Life Autopilot – Tasks Scheduled 🚀"

    raw_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode()

    gmail_service.users().messages().send(
        userId='me',
        body={'raw': raw_message}
    ).execute()


def home(request):
    tasks = None

    if request.method == "POST":
        
        if 'credentials' not in request.session:
            return redirect('/activate/')

        goal = request.POST['goal']
        email = request.POST['email']

        tasks = task_breakdown_agent(goal)
        schedule = scheduler_agent(tasks)

        calendar_service, gmail_service = get_services(request)

        create_calendar_events(calendar_service, schedule)
        send_email(gmail_service, email)

    return render(request, 'home.html', {'tasks': tasks})




def activate_autopilot(request):
    flow = Flow.from_client_secrets_file(
        'credentials.json',
        scopes=SCOPES,
        redirect_uri='http://127.0.0.1:8000/callback/'
    )

    authorization_url, state = flow.authorization_url(
        access_type='offline',
        prompt='consent'
    )

    request.session['state'] = state
    return redirect(authorization_url)

def callback(request):
    flow = Flow.from_client_secrets_file(
        'credentials.json',
        scopes=SCOPES,
        redirect_uri='http://127.0.0.1:8000/callback/'
    )

    flow.fetch_token(authorization_response=request.build_absolute_uri())
    creds = flow.credentials

    
    request.session['credentials'] = {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'client_secret': creds.client_secret,
        'scopes': creds.scopes
    }

    return redirect('/')
