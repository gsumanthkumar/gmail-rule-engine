# fetch_emails.py
import os
import base64
import json
import re
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime
from database import init_db, insert_email

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]
CREDENTIALS_PATH = os.path.join("config", "credentials.json")
TOKEN_PATH = "token.json"

def authenticate():
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    service = build("gmail", "v1", credentials=creds)
    return service

def get_header(headers, name):
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value")
    return None

def get_body_from_payload(payload):
    """
    Tries to extract a readable plain text body from payload
    """
    body = ""
    if "parts" in payload:
        for part in payload["parts"]:
            mime = part.get("mimeType", "")
            if mime == "text/plain" and part.get("body", {}).get("data"):
                data = part["body"]["data"]
                text = base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
                body += text
            elif part.get("parts"):
                # nested parts
                body += get_body_from_payload(part)
    else:
        if payload.get("body", {}).get("data"):
            data = payload["body"]["data"]
            body = base64.urlsafe_b64decode(data.encode("ASCII")).decode("utf-8", errors="replace")
    # sanitize large whitespace
    body = re.sub(r"\s+", " ", body).strip()
    return body

def parse_message(msg):
    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    sender = get_header(headers, "From") or ""
    receiver = get_header(headers, "To") or ""
    subject = get_header(headers, "Subject") or ""
    date = get_header(headers, "Date") or ""
    received_at = ""
    try:
        # try parsing to ISO
        dt = None
        from email.utils import parsedate_to_datetime
        dt = parsedate_to_datetime(date)
        if dt:
            received_at = dt.isoformat()
    except Exception:
        received_at = date

    body = get_body_from_payload(payload) or msg.get("snippet", "")
    labels = msg.get("labelIds", [])
    return {
        "id": msg.get("id"),
        "thread_id": msg.get("threadId"),
        "sender": sender,
        "receiver": receiver,
        "subject": subject,
        "body": body,
        "received_at": received_at,
        "labels": labels
    }

def fetch_and_store(service, max_results=200):
    init_db()
    try:
        res = service.users().messages().list(userId="me", q="in:inbox", maxResults=max_results).execute()
        messages = res.get("messages", [])
        print(f"Found {len(messages)} messages (ids).")
        count = 0
        for m in messages:
            msg = service.users().messages().get(userId="me", id=m["id"], format="full").execute()
            parsed = parse_message(msg)
            insert_email(parsed)
            count += 1
        print(f"Inserted {count} messages into DB.")
    except HttpError as error:
        print(f"An error occurred: {error}")

if __name__ == "__main__":
    svc = authenticate()
    fetch_and_store(svc, max_results=500)
