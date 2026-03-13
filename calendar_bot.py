import datetime
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

CHAT_ID = 8615773247

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
]

def get_calendar_service():

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    service = build("calendar", "v3", credentials=creds)

    return service


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "✅ Sahil's Calendar Assistant is running.\n\nCommands:\n/briefing\n/today"
    )


async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text("Checking today's schedule...")

    service = get_calendar_service()

    now = datetime.datetime.utcnow().isoformat() + "Z"

    events = (
        service.events()
        .list(
            calendarId="primary",
            timeMin=now,
            maxResults=10,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
        .get("items", [])
    )

    if not events:
        await update.message.reply_text("You have no upcoming events.")
        return

    message = "📅 Upcoming Events\n\n"

    for event in events:

        start = event["start"].get("dateTime", event["start"].get("date"))

        message += f"{start}\n{event.get('summary')}\n\n"

    await update.message.reply_text(message)


async def briefing(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "☀️ Good morning Sahil.\n\nUse /today to see your events."
    )


if __name__ == "__main__":

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("today", today))
    app.add_handler(CommandHandler("briefing", briefing))

    print("Assistant running...")

    app.run_polling()
