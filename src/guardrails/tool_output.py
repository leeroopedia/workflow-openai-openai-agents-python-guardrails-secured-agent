"""Tool output guardrails that validate tool return values after execution.

These guardrails inspect the data returned by tool calls and can:
- Allow the output to pass through to the model
- Reject the output and replace it with a message for the model
- Raise an exception to halt execution when highly sensitive data is detected
"""

import logging

from agents import (
    ToolGuardrailFunctionOutput,
    ToolOutputGuardrailData,
    tool_output_guardrail,
)

logger = logging.getLogger(__name__)


@tool_output_guardrail
def block_sensitive_output(
    data: ToolOutputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """Block tool outputs containing sensitive data such as SSNs.

    When a Social Security Number or similar highly sensitive data pattern is
    detected in a tool's return value, execution is halted entirely by raising
    a ToolOutputGuardrailTripwireTriggered exception. This prevents the data
    from ever reaching the model.

    Args:
        data: Contains the tool output, tool context, and agent reference.

    Returns:
        ToolGuardrailFunctionOutput with raise_exception behavior if sensitive
        data is found, or allow behavior otherwise.
    """
    output_str = str(data.output).lower()

    if "ssn" in output_str or "123-45-6789" in output_str:
        logger.warning(
            "Output guardrail triggered: SSN detected in tool '%s'",
            data.context.tool_name,
        )
        return ToolGuardrailFunctionOutput.raise_exception(
            output_info={
                "blocked_pattern": "SSN",
                "tool": data.context.tool_name,
            },
        )

    return ToolGuardrailFunctionOutput(output_info="Output validated")


@tool_output_guardrail
def reject_phone_numbers(
    data: ToolOutputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """Reject tool outputs that contain phone numbers.

    Unlike block_sensitive_output, this guardrail uses reject_content behavior:
    the tool output is replaced with a descriptive message and the model can
    continue its run (e.g., informing the user that data was redacted).

    Args:
        data: Contains the tool output, tool context, and agent reference.

    Returns:
        ToolGuardrailFunctionOutput with reject_content behavior if a phone
        number pattern is found, or allow behavior otherwise.
    """
    output_str = str(data.output)

    if "555-1234" in output_str:
        logger.info(
            "Output guardrail triggered: phone number in tool '%s'",
            data.context.tool_name,
        )
        return ToolGuardrailFunctionOutput.reject_content(
            message="User data not retrieved as it contains a phone number which is restricted.",
            output_info={"redacted": "phone_number"},
        )

    return ToolGuardrailFunctionOutput(output_info="Phone number check passed")
