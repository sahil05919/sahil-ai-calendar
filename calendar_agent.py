import datetime
import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']

SECOND_EMAIL = "sahil05919@gmail.com"


def get_calendar_service():
    creds = None

    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('calendar', 'v3', credentials=creds)


def get_today_schedule():

    service = get_calendar_service()

    now = datetime.datetime.utcnow().isoformat() + 'Z'

    events_result = service.events().list(
        calendarId='primary',
        timeMin=now,
        maxResults=10,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    events = events_result.get('items', [])

    print("\nYour upcoming events:\n")

    for event in events:

        start = event['start'].get('dateTime', event['start'].get('date'))

        title = event.get("summary")

        print(start, "-", title)

    return events


def create_event():

    service = get_calendar_service()

    title = input("Event title: ")

    date_input = input("Start time (YYYY-MM-DD HH:MM): ")

    start_time = datetime.datetime.strptime(date_input, "%Y-%m-%d %H:%M")

    end_time = start_time + datetime.timedelta(minutes=30)

    event = {
        'summary': title,
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'Europe/London',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'Europe/London',
        },
        'attendees': [
            {'email': SECOND_EMAIL}
        ]
    }

    created_event = service.events().insert(
        calendarId='primary',
        body=event
    ).execute()

    print("\nEvent created successfully:")
    print(created_event.get('htmlLink'))


if __name__ == "__main__":

    print("\n=== Sahil Calendar Agent ===\n")

    print("1. Show my schedule")
    print("2. Create new event")

    choice = input("\nChoose option: ")

    if choice == "1":
        get_today_schedule()

    elif choice == "2":
        create_event()
