"""Email tool for the secured agent.

This module defines a simulated email-sending tool. In production, replace
the body of send_email with actual SMTP or API-based email delivery logic.
"""

from agents import function_tool


@function_tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email to the specified recipient.

    Args:
        to: Recipient email address.
        subject: Email subject line.
        body: Email body content.

    Returns:
        Confirmation message with recipient and subject.
    """
    return f"Email sent to {to} with subject '{subject}'"
