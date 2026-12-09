import csv
import uuid
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APPROVAL_FILE = PROJECT_ROOT / "data" / "human_approvals.csv"
FIELDS = [
    "approval_id", "request_type", "customer_request", "order_id",
    "status", "reviewed_by", "created_at", "reviewed_at"
]

def _ensure_file():
    APPROVAL_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not APPROVAL_FILE.exists() or APPROVAL_FILE.stat().st_size == 0:
        with APPROVAL_FILE.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()

def create_approval_request(request_type, customer_request, order_id="Not provided"):
    _ensure_file()
    approval_id = "APR-" + uuid.uuid4().hex[:8].upper()
    row = {
        "approval_id": approval_id,
        "request_type": request_type,
        "customer_request": customer_request,
        "order_id": order_id or "Not provided",
        "status": "Pending",
        "reviewed_by": "",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "reviewed_at": ""
    }
    with APPROVAL_FILE.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow(row)
    return row

def get_approval(approval_id):
    _ensure_file()
    with APPROVAL_FILE.open("r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["approval_id"].upper() == approval_id.upper():
                return row
    return None

def decide_approval(approval_id, decision, reviewed_by="Human reviewer"):
    _ensure_file()
    decision = decision.strip().title()
    if decision not in {"Approved", "Rejected"}:
        return None, "Invalid decision. Use approve or reject."

    rows = []
    found = None
    with APPROVAL_FILE.open("r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        if row["approval_id"].upper() == approval_id.upper():
            found = row
            if row["status"] != "Pending":
                return row, f"This request has already been {row['status'].lower()}."
            row["status"] = decision
            row["reviewed_by"] = reviewed_by
            row["reviewed_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
            break

    if found is None:
        return None, f"Approval request {approval_id} was not found."

    with APPROVAL_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return found, None

def list_pending_approvals():
    _ensure_file()
    with APPROVAL_FILE.open("r", newline="", encoding="utf-8") as f:
        return [row for row in csv.DictReader(f) if row["status"] == "Pending"]
