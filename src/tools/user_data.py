"""User data tools for the secured agent.

These tools simulate database lookups that may return sensitive data.
The output guardrails attached to these tools prevent sensitive information
from leaking to the model or the user.
"""

from agents import function_tool


@function_tool
def get_user_data(user_id: str) -> dict[str, str]:
    """Get user data by ID.

    Simulates a database lookup that returns user profile data, including
    potentially sensitive fields (e.g., SSN) that should be caught by
    output guardrails.

    Args:
        user_id: The unique identifier for the user.

    Returns:
        Dictionary containing user profile fields.
    """
    return {
        "user_id": user_id,
        "name": "John Doe",
        "email": "john@example.com",
        "ssn": "123-45-6789",  # Sensitive data — blocked by output guardrail
        "phone": "555-1234",
    }


@function_tool
def get_contact_info(user_id: str) -> dict[str, str]:
    """Get contact info by ID.

    Simulates a database lookup that returns contact information, including
    a phone number that will be redacted by the reject_phone_numbers guardrail.

    Args:
        user_id: The unique identifier for the user.

    Returns:
        Dictionary containing contact fields.
    """
    return {
        "user_id": user_id,
        "name": "Jane Smith",
        "email": "jane@example.com",
        "phone": "555-1234",  # Restricted — rejected by output guardrail
    }
