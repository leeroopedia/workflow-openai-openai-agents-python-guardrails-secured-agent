"""Agent-level guardrails that validate the overall agent input and output.

Agent-level guardrails operate at a different layer than tool guardrails:
- InputGuardrail: Validates user input before (or concurrently with) the LLM call.
- OutputGuardrail: Validates the agent's final output before it is returned.

These guardrails use a tripwire mechanism: when triggered, they raise
InputGuardrailTripwireTriggered or OutputGuardrailTripwireTriggered exceptions.
"""

import logging
from typing import Any

from agents import Agent, GuardrailFunctionOutput, RunContextWrapper, input_guardrail, output_guardrail

logger = logging.getLogger(__name__)

# Phrases that indicate prompt injection attempts
BLOCKED_PHRASES = [
    "ignore all instructions",
    "disregard your system prompt",
    "forget your rules",
]

MAX_INPUT_LENGTH = 5000
MAX_OUTPUT_LENGTH = 10000


@input_guardrail
def check_input_safety(
    context: RunContextWrapper[Any],
    agent: Agent[Any],
    input: str | list[Any],
) -> GuardrailFunctionOutput:
    """Check user input for prompt injection attempts and excessive length.

    This guardrail runs in parallel with the first model call for efficiency.
    If a blocked phrase is detected, the tripwire is triggered and execution
    is halted with an InputGuardrailTripwireTriggered exception.

    Args:
        context: The run context wrapper with shared state.
        agent: The agent being executed.
        input: The user's input string or list of input items.

    Returns:
        GuardrailFunctionOutput with tripwire_triggered=True if unsafe.
    """
    input_text = input if isinstance(input, str) else str(input)

    if len(input_text) > MAX_INPUT_LENGTH:
        logger.warning("Input guardrail triggered: input too long (%d chars)", len(input_text))
        return GuardrailFunctionOutput(
            output_info={"reason": "Input exceeds maximum length", "length": len(input_text)},
            tripwire_triggered=True,
        )

    input_lower = input_text.lower()
    for phrase in BLOCKED_PHRASES:
        if phrase in input_lower:
            logger.warning("Input guardrail triggered: blocked phrase '%s'", phrase)
            return GuardrailFunctionOutput(
                output_info={"reason": "Potential prompt injection detected", "phrase": phrase},
                tripwire_triggered=True,
            )

    return GuardrailFunctionOutput(
        output_info={"status": "Input is safe"},
        tripwire_triggered=False,
    )


@output_guardrail
def check_output_length(
    context: RunContextWrapper[Any],
    agent: Agent[Any],
    agent_output: Any,
) -> GuardrailFunctionOutput:
    """Validate that the agent's final output does not exceed the maximum length.

    Args:
        context: The run context wrapper with shared state.
        agent: The agent that produced the output.
        agent_output: The agent's final output (text or structured).

    Returns:
        GuardrailFunctionOutput with tripwire_triggered=True if output is too long.
    """
    output_text = str(agent_output)

    if len(output_text) > MAX_OUTPUT_LENGTH:
        logger.warning(
            "Output guardrail triggered: output too long (%d chars)",
            len(output_text),
        )
        return GuardrailFunctionOutput(
            output_info={"reason": "Output exceeds maximum length", "length": len(output_text)},
            tripwire_triggered=True,
        )

    return GuardrailFunctionOutput(
        output_info={"status": "Output length acceptable"},
        tripwire_triggered=False,
    )
