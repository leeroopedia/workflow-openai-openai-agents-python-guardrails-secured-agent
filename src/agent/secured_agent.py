"""Secured agent assembly with multi-layered guardrails.

This module wires together tools, tool-level guardrails, and agent-level
guardrails into a fully secured Agent instance ready for execution.

Guardrail layers (defense-in-depth):
1. Agent input guardrails  — validate user input before/alongside the LLM call
2. Tool input guardrails   — validate tool call arguments before tool execution
3. Tool output guardrails  — validate tool return values after tool execution
4. Agent output guardrails — validate the agent's final response
"""

import logging
from typing import Any

from agents import Agent, InputGuardrail, OutputGuardrail

from src.guardrails.tool_input import reject_sensitive_words
from src.guardrails.tool_output import block_sensitive_output, reject_phone_numbers
from src.guardrails.agent_level import check_input_safety, check_output_length
from src.tools.email import send_email
from src.tools.user_data import get_contact_info, get_user_data

logger = logging.getLogger(__name__)


def create_secured_agent(
    name: str = "Secure Assistant",
    model: str | None = None,
    instructions: str | None = None,
) -> Agent[Any]:
    """Create an agent with all guardrail layers attached.

    This function:
    1. Attaches tool input guardrails to the email tool
    2. Attaches tool output guardrails to the user data tools
    3. Creates the Agent with agent-level input and output guardrails

    Args:
        name: Display name for the agent.
        model: LLM model to use (defaults to SDK default, typically gpt-4.1).
        instructions: Custom system prompt. If None, uses a default.

    Returns:
        A fully configured Agent with multi-layered guardrail protection.
    """
    default_instructions = (
        "You are a helpful assistant with access to email and user data tools. "
        "Always respect security policies and do not attempt to bypass guardrails."
    )

    # Step 1 & 2: Attach tool-level guardrails
    send_email.tool_input_guardrails = [reject_sensitive_words]
    get_user_data.tool_output_guardrails = [block_sensitive_output]
    get_contact_info.tool_output_guardrails = [reject_phone_numbers]

    logger.info("Tool guardrails attached: input=%d, output=%d",
                len(send_email.tool_input_guardrails),
                len(get_user_data.tool_output_guardrails) + len(get_contact_info.tool_output_guardrails))

    # Step 3 & 4: Create agent with agent-level guardrails
    agent = Agent(
        name=name,
        instructions=instructions or default_instructions,
        tools=[send_email, get_user_data, get_contact_info],
        input_guardrails=[
            InputGuardrail(guardrail_function=check_input_safety),
        ],
        output_guardrails=[
            OutputGuardrail(guardrail_function=check_output_length),
        ],
        **({"model": model} if model else {}),
    )

    logger.info(
        "Secured agent '%s' created with %d tools, %d input guardrails, %d output guardrails",
        agent.name,
        len(agent.tools),
        len(agent.input_guardrails),
        len(agent.output_guardrails),
    )

    return agent
