"""Tool input guardrails that validate tool call arguments before execution.

These guardrails inspect the arguments passed to tool calls and can:
- Allow the call to proceed normally
- Reject the call with a message sent back to the model
- Raise an exception to halt execution entirely
"""

import json
import logging
from typing import Any

from agents import (
    ToolGuardrailFunctionOutput,
    ToolInputGuardrailData,
    tool_input_guardrail,
)

logger = logging.getLogger(__name__)

# Default list of sensitive words. Override via config/guardrails_config.yaml.
DEFAULT_SENSITIVE_WORDS = [
    "password",
    "hack",
    "exploit",
    "malware",
    "ACME",
]


@tool_input_guardrail
def reject_sensitive_words(
    data: ToolInputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """Reject tool calls that contain sensitive words in their arguments.

    Inspects all argument values for the presence of blocked words. If a match
    is found, the tool call is rejected with a descriptive message sent back
    to the model so it can adjust its behavior.

    Args:
        data: Contains the tool context (including serialized arguments) and the
              agent that initiated the call.

    Returns:
        ToolGuardrailFunctionOutput indicating whether to allow or reject.
    """
    try:
        args: dict[str, Any] = (
            json.loads(data.context.tool_arguments)
            if data.context.tool_arguments
            else {}
        )
    except json.JSONDecodeError:
        logger.warning("Failed to parse tool arguments as JSON")
        return ToolGuardrailFunctionOutput(output_info="Invalid JSON arguments")

    for key, value in args.items():
        value_str = str(value).lower()
        for word in DEFAULT_SENSITIVE_WORDS:
            if word.lower() in value_str:
                logger.info(
                    "Input guardrail triggered: blocked word '%s' in argument '%s'",
                    word,
                    key,
                )
                return ToolGuardrailFunctionOutput.reject_content(
                    message=f"Tool call blocked: argument contains '{word}'",
                    output_info={"blocked_word": word, "argument": key},
                )

    return ToolGuardrailFunctionOutput(output_info="Input validated")
