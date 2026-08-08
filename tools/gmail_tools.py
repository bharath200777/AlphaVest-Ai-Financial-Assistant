"""
Gmail sending tool for delivering investment reports via email.
Wraps the Gmail API service from services/gmail_service.py.
"""

from langchain_core.tools import tool


@tool
def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Send an email via Gmail with the given subject and body.

    Use this tool when the user requests sending a research report or
    investment summary to an email address.

    Args:
        to_email: Recipient email address (e.g. 'investor@example.com')
        subject: Email subject line
        body: Plain-text email body content

    Returns:
        Confirmation message or error description.
    """
    try:
        from services.gmail_service import GmailService

        gmail = GmailService()
        result = gmail.send_message(
            to=to_email,
            subject=subject,
            body=body,
        )
        return f"✅ Email sent successfully to {to_email}. Message ID: {result.get('id', 'N/A')}"

    except FileNotFoundError:
        return (
            "❌ Gmail credentials not found. Please set up Google OAuth2 credentials.\n"
            "1. Go to Google Cloud Console → APIs & Services → Credentials\n"
            "2. Create OAuth2 credentials and download as credentials.json\n"
            "3. Place credentials.json in the project root"
        )
    except Exception as e:
        return f"❌ Failed to send email: {str(e)}"


@tool
def send_email_with_attachment(
    to_email: str, subject: str, body: str, attachment_path: str
) -> str:
    """
    Send an email via Gmail with a file attachment (e.g. PDF report).

    Args:
        to_email: Recipient email address
        subject: Email subject line
        body: Plain-text email body content
        attachment_path: Path to the file to attach

    Returns:
        Confirmation message or error description.
    """
    try:
        from services.gmail_service import GmailService

        gmail = GmailService()
        result = gmail.send_message(
            to=to_email,
            subject=subject,
            body=body,
            attachment_path=attachment_path,
        )
        return f"✅ Email with attachment sent to {to_email}. Message ID: {result.get('id', 'N/A')}"

    except FileNotFoundError:
        return "❌ Gmail credentials not found. Please configure Google OAuth2."
    except Exception as e:
        return f"❌ Failed to send email with attachment: {str(e)}"


# Export list for agent tool registration
gmail_tools = [send_email, send_email_with_attachment]
