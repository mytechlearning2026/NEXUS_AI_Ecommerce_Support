
import csv
import os
import uuid
import smtplib

from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv
from crewai.tools import tool


# Load environment variables from the project root .env file
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# File paths
TICKET_FILE = PROJECT_ROOT / "data" / "support_tickets.csv"

# Support notification recipient
SUPPORT_EMAIL = "testingmailforstudy@gmail.com"


def send_support_email(ticket_id, customer_name, issue, priority):
    """
    Send a support escalation notification through Gmail.
    """

    sender_email = os.getenv("GMAIL_SENDER_EMAIL")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        raise ValueError(
            "Gmail credentials are missing. Check your .env file."
        )

    message = EmailMessage()

    message["Subject"] = (
        f"NEXUS AI Support Escalation - {ticket_id}"
    )

    message["From"] = sender_email
    message["To"] = SUPPORT_EMAIL

    message.set_content(
        f"""
NEXUS AI - SUPPORT ESCALATION

A new customer support ticket has been created.

Ticket ID: {ticket_id}
Customer Name: {customer_name}
Issue: {issue}
Priority: {priority}
Status: Open

Please review this ticket and take the necessary action.

This is an automated notification from NEXUS AI.
"""
    )

    # Connect to Gmail using secure SMTP
    with smtplib.SMTP_SSL(
        "smtp.gmail.com", 465, timeout=20
    ) as server:

        server.login(
            sender_email,
            app_password.replace(" ", "")
        )

        server.send_message(message)


@tool("Support Escalation Tool")
def support_escalation_tool(
    customer_name: str,
    issue: str,
    priority: str
) -> str:
    """
    Create a support ticket in CSV and send a Gmail
    notification to the human support team.
    """

    if not customer_name or not customer_name.strip():
        return "Customer name is required."

    if not issue or not issue.strip():
        return "Customer issue is required."

    allowed_priorities = ["Low", "Medium", "High", "Urgent"]
    normalized_priority = priority.strip().capitalize()

    if normalized_priority not in allowed_priorities:
        return "Invalid priority. Use Low, Medium, High or Urgent."

    try:
        # Generate unique ticket ID
        ticket_id = "TKT-" + uuid.uuid4().hex[:8].upper()

        new_ticket = {
            "ticket_id": ticket_id,
            "customer_name": customer_name.strip(),
            "issue": issue.strip(),
            "priority": normalized_priority,
            "status": "Open"
        }

        # Ensure the data directory exists
        TICKET_FILE.parent.mkdir(parents=True, exist_ok=True)

        # Save ticket to CSV
        file_exists = TICKET_FILE.exists()
        write_header = (
            not file_exists or TICKET_FILE.stat().st_size == 0
        )

        with open(
            TICKET_FILE,
            mode="a",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            fieldnames = [
                "ticket_id",
                "customer_name",
                "issue",
                "priority",
                "status"
            ]

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames
            )

            if write_header:
                writer.writeheader()

            writer.writerow(new_ticket)

        # Send Gmail notification
        try:
            send_support_email(
                ticket_id,
                customer_name.strip(),
                issue.strip(),
                normalized_priority
            )

            email_status = (
                f"Email notification sent to {SUPPORT_EMAIL}."
            )

        except Exception as email_error:
            email_status = (
                "Ticket saved successfully, but email notification "
                f"failed: {email_error}"
            )

        return (
            f"Support ticket created successfully. "
            f"Ticket ID: {ticket_id}. "
            f"Status: Open. "
            f"Saved in CSV for human support review. "
            f"{email_status}"
        )

    except Exception as error:
        return f"Unable to create support ticket: {error}"
