# process_rules.py
import os
import json
from datetime import datetime, timezone, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from database import get_all_emails, mark_processed
from typing import Dict, Any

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

def load_rules(path="rules.json"):
    with open(path, "r") as f:
        return json.load(f)

def evaluate_condition(email: Dict[str, Any], cond: Dict[str, Any]) -> bool:
    field = cond["field"]
    pred = cond["predicate"]
    val = cond["value"]

    field_value = (email.get(field) or "").lower() if field != "received_at" else email.get("received_at")

    if field == "received_at":
        # val is number of days
        try:
            email_dt = datetime.fromisoformat(field_value)
            now = datetime.now(timezone.utc)
            delta_days = (now - email_dt).total_seconds() / (3600*24)
            if pred == "less_than_days":
                return delta_days < float(val)
            if pred == "greater_than_days":
                return delta_days > float(val)
        except Exception:
            return False

    if not isinstance(field_value, str):
        field_value = str(field_value)

    field_value = field_value.lower()
    val_str = str(val).lower()

    if pred == "contains":
        return val_str in field_value
    if pred == "does_not_contain":
        return val_str not in field_value
    if pred == "equals":
        return field_value == val_str
    if pred == "not_equals":
        return field_value != val_str

    return False

def rule_matches(email, rule) -> bool:
    conds = rule.get("conditions", [])
    predicate = rule.get("predicate", "All").lower()
    results = [evaluate_condition(email, c) for c in conds]
    if predicate == "all":
        return all(results)
    else:
        return any(results)

def ensure_label(service, label_name):
    # fetch labels, create if necessary, return labelId
    labels = service.users().labels().list(userId="me").execute().get("labels", [])
    for l in labels:
        if l.get("name") == label_name:
            return l.get("id")
    body = {"name": label_name, "labelListVisibility": "labelShow", "messageListVisibility": "show"}
    created = service.users().labels().create(userId="me", body=body).execute()
    return created.get("id")

def apply_actions(service, msg_id, actions):
    modify_body = {"addLabelIds": [], "removeLabelIds": []}
    for a in actions:
        t = a.get("type")
        if t == "mark_as_read":
            # remove UNREAD label
            modify_body.setdefault("removeLabelIds", [])
            modify_body["removeLabelIds"].append("UNREAD")
        elif t == "mark_as_unread":
            modify_body.setdefault("addLabelIds", [])
            modify_body["addLabelIds"].append("UNREAD")
        elif t == "add_label" or t == "move":
            label_name = a.get("label") or a.get("to")
            if label_name:
                label_id = ensure_label(service, label_name)
                modify_body.setdefault("addLabelIds", [])
                modify_body["addLabelIds"].append(label_id)
        # more actions can be added here

    # dedupe lists
    if modify_body.get("addLabelIds"):
        modify_body["addLabelIds"] = list(set(modify_body["addLabelIds"]))
    if modify_body.get("removeLabelIds"):
        modify_body["removeLabelIds"] = list(set(modify_body["removeLabelIds"]))
    if modify_body.get("addLabelIds") or modify_body.get("removeLabelIds"):
        service.users().messages().modify(userId="me", id=msg_id, body=modify_body).execute()

def main():
    svc = authenticate()
    rules = load_rules("rules.json")
    emails = get_all_emails(limit=5000)
    changed = 0
    for e in emails:
        # convert sqlite Row to dict
        email = dict(e)
        for rule in rules:
            if rule_matches(email, rule):
                apply_actions(svc, email["id"], rule.get("actions", []))
                mark_processed(email["id"])
                changed += 1
                # once matched and actions applied, optionally break to avoid multiple rules
                # if you want multiple rules to apply, remove this break
                break
    print(f"Processed {changed} emails with rules.")

if __name__ == "__main__":
    main()
