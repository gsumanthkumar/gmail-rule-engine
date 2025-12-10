# tests/test_app.py
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock
from process_rules import evaluate_condition, rule_matches, apply_actions

def make_email(subject="Hello", sender="hr@test.com", days_ago=0):
    dt = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return {
        "subject": subject,
        "sender": sender,
        "received_at": dt.isoformat(),
        "body": "Sample body"
    }

def test_contains_predicate():
    email = make_email(subject="Interview Confirmation")
    cond = {"field": "subject", "predicate": "contains", "value": "Interview"}
    assert evaluate_condition(email, cond) is True

def test_date_predicate_less_than():
    email = make_email(days_ago=1)
    cond = {"field": "received_at", "predicate": "less_than_days", "value": 2}
    assert evaluate_condition(email, cond) is True

def test_rule_any_and_all():
    email = make_email(subject="Offer Letter", sender="company@test.com")
    rule_all = {
        "predicate":"All",
        "conditions":[
            {"field":"subject","predicate":"contains","value":"Offer"},
            {"field":"sender","predicate":"contains","value":"company"}
        ]
    }
    assert rule_matches(email, rule_all)

def test_mark_as_read_action():
    # Mock Gmail API
    service = Mock()
    service.users.return_value.messages.return_value.modify.return_value.execute.return_value = {}

    apply_actions(service, "123", [{"type":"mark_as_read"}])

    modify_call = service.users().messages().modify
    modify_call.assert_called()
    args, kwargs = modify_call.call_args
    body = kwargs["body"]

    assert "removeLabelIds" in body
    assert "UNREAD" in body["removeLabelIds"]
