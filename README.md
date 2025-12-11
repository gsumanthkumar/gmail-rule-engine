# 📬 Gmail Rule Engine — Backend Assignment

A standalone Python-based Gmail automation engine that:

- Authenticates using the **Gmail API (OAuth 2.0)**
- Fetches emails from the Inbox
- Stores them in a **relational database (SQLite)**
- Applies **rule-based filtering** using JSON rules
- Performs Gmail actions such as:
  - **Mark as read**
  - **Mark as unread**
  - **Move message / Add label**

This project implements all functionality described in the assignment requirements.

---

## 🚀 Features

### 🔐 Gmail API OAuth  
Uses Google’s official libraries (`google-api-python-client`, `google-auth-oauthlib`).

### 📥 Email Fetching  
- Fetches Inbox messages using Gmail REST API (no IMAP)  
- Parses subject, sender, receiver, body, received date, and labels  
- Stores emails in SQLite (`emails.db`)

### 🧠 Rule Engine  
Rules are defined in `rules.json` using:

**Fields**  
- `sender`, `receiver`, `subject`, `body`, `received_at`

**String Predicates**  
- `contains`, `does_not_contain`, `equals`, `not_equals`

**Date Predicates**  
- `less_than_days`, `greater_than_days`

**Rule-Level Predicate**  
- `"All"` → all conditions must match  
- `"Any"` → at least one must match  

### ⚙️ Actions  
- `mark_as_read`  
- `mark_as_unread`  
- `add_label` / `move` (creates label if missing)

### 🗄 Database  
- Relational SQLite database  
- Fields: id, threadId, sender, subject, body, received_at, labels, processed flag

### 🧪 Test Cases (Bonus Requirement)  
Includes unit tests for:
- Predicate logic  
- Date evaluation  
- Rule matching  
- Action behavior (mock Gmail API)

---

## 📁 Project Structure

```
gmail-rule-engine/
│
├── fetch_emails.py          # Fetches emails from Gmail API and stores in DB
├── process_rules.py         # Loads rules.json, evaluates rules, performs actions
├── database.py              # SQLite operations
├── rules.json               # Rule definitions
├── check_db.py              # Helper for inspecting DB
├── requirements.txt
├── README.md
├── config/
│    └── credentials.json    # OAuth credentials (not committed)
└── tests/
     └── test_app.py         # Unit tests
```

---

## 🛠 Installation

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/gsumanthkumar/gmail-rule-engine.git
cd gmail-rule-engine
```

### 2️⃣ Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate     # Windows
# or
source venv/bin/activate # macOS/Linux
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🔐 Google Cloud Setup (OAuth 2.0)

### Step 1 — Create a Google Cloud Project  
https://console.cloud.google.com/

### Step 2 — Enable Gmail API  
`APIs & Services → Enable APIs → Gmail API`

### Step 3 — Configure OAuth Consent Screen  
- User Type: **External**  
- Add your Gmail as **Test User**  
- Enter basic app information

### Step 4 — Create OAuth Credentials  
`Credentials → Create Credentials → OAuth Client ID → Desktop App`

Download the generated JSON and save it as:

```
config/credentials.json
```

Do **NOT** commit this file.

---

## 📥 Fetching Emails

Run:

```bash
python fetch_emails.py
```

On first run:

- Browser will open → choose your Google account  
- Allow permissions ("This app isn’t verified" → Advanced → Continue)  
- Script fetches emails and stores them in `emails.db`

Verify stored emails:

```bash
python check_db.py
```

---

## 🧠 Rule System

Example `rules.json`:

```json
[
  {
    "name": "LinkedIn messages",
    "predicate": "Any",
    "conditions": [
      { "field": "sender", "predicate": "contains", "value": "linkedin.com" },
      { "field": "subject", "predicate": "contains", "value": "LinkedIn" }
    ],
    "actions": [
      { "type": "mark_as_read" }
    ]
  },
  {
    "name": "Interview rule",
    "predicate": "All",
    "conditions": [
      { "field": "sender", "predicate": "contains", "value": "tenmiles.com" },
      { "field": "subject", "predicate": "contains", "value": "Interview" },
      { "field": "received_at", "predicate": "less_than_days", "value": 2 }
    ],
    "actions": [
      { "type": "add_label", "label": "Interview" },
      { "type": "mark_as_read" }
    ]
  }
]
```

---

## ⚙️ Processing Rules

Run:

```bash
python process_rules.py
```

Example output:

```
Processed 144 emails with rules.
```

Actions will reflect in Gmail immediately.

---

## 🧪 Running Tests

```bash
pytest -q
```

Expected output:

```
.....
```

Tests cover:
- Predicate evaluation  
- Date comparisons  
- Rule-level ALL/ANY  
- Action mocking  

---

## ❗ Important: .gitignore

```
config/credentials.json
token.json
emails.db
__pycache__/
*.pyc
```

---

## 📹 Video Demonstration (for submission)

Include in recording:

1. Project overview  
2. Running `fetch_emails.py`  
3. DB contents  
4. Editing `rules.json`  
5. Running `process_rules.py`  
6. Showing Gmail changes  
7. Running tests  

Duration: **3–6 minutes**

---

## ✅ Summary

This project fulfills all requirements:
- Gmail API (OAuth)
- Email fetch + DB storage
- Rule engine
- All predicates & actions
- Tests
- Clear README
