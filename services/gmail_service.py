"""
Gmail API service for sending investment reports via email.

Handles OAuth2 authentication and message composition with optional
file attachments.
"""

import base64
import mimetypes
import os
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from config.settings import get_settings


class GmailService:
    """Wraps Gmail API for sending emails with optional attachments."""

    SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self._service = None

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2 credentials."""
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build

        creds = None
        token_path = self.settings.google_token_path
        credentials_path = self.settings.google_credentials_path

        # Check for existing token
        if Path(token_path).exists():
            try:
                # Load using the scopes already saved in the token file
                creds = Credentials.from_authorized_user_file(token_path)
            except Exception:
                # Fallback to default scopes if loading fails
                creds = Credentials.from_authorized_user_file(token_path, self.SCOPES)

        # If no valid credentials, run OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception:
                    # If refresh fails (e.g. invalid scopes or revoked grant), trigger re-auth
                    creds = None

            # Re-check credentials status after potential refresh attempt
            if not creds or not creds.valid:
                if not Path(credentials_path).exists():
                    raise FileNotFoundError(
                        f"Gmail credentials not found at '{credentials_path}'. "
                        "Please download OAuth2 credentials from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path, self.SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save token for future use
            with open(token_path, "w") as token_file:
                token_file.write(creds.to_json())

        self._service = build("gmail", "v1", credentials=creds)

    @property
    def service(self):
        """Lazy-initialised Gmail API service."""
        if self._service is None:
            self._authenticate()
        return self._service

    def send_message(
        self,
        to: str,
        subject: str,
        body: str,
        attachment_path: str | None = None,
    ) -> dict:
        """
        Send an email via Gmail API.

        Args:
            to: Recipient email address.
            subject: Email subject line.
            body: Plain-text body.
            attachment_path: Optional path to a file to attach.

        Returns:
            Gmail API response dict with 'id' and 'labelIds'.
        """
        if attachment_path:
            message = self._create_message_with_attachment(
                to, subject, body, attachment_path
            )
        else:
            message = self._create_message(to, subject, body)

        return (
            self.service.users()
            .messages()
            .send(userId="me", body=message)
            .execute()
        )

    @staticmethod
    def _create_message(to: str, subject: str, body: str) -> dict:
        """Create a plain-text email message."""
        msg = MIMEText(body)
        msg["to"] = to
        msg["subject"] = subject
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        return {"raw": raw}

    @staticmethod
    def _create_message_with_attachment(
        to: str, subject: str, body: str, file_path: str
    ) -> dict:
        """Create an email message with a file attachment."""
        msg = MIMEMultipart()
        msg["to"] = to
        msg["subject"] = subject

        msg.attach(MIMEText(body))

        # Attach file
        path = Path(file_path)
        content_type, _ = mimetypes.guess_type(str(path))
        if content_type is None:
            content_type = "application/octet-stream"

        main_type, sub_type = content_type.split("/", 1)

        with open(path, "rb") as f:
            attachment = MIMEBase(main_type, sub_type)
            attachment.set_payload(f.read())

        from email import encoders
        encoders.encode_base64(attachment)
        attachment.add_header(
            "Content-Disposition", "attachment", filename=path.name
        )
        msg.attach(attachment)

        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        return {"raw": raw}
