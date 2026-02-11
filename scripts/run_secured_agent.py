#!/usr/bin/env python3
"""
Run the guardrails-secured agent with example scenarios.

Demonstrates the four guardrail behaviors:
1. Normal operation (all guardrails pass)
2. Tool input guardrail rejection (blocked word in arguments)
3. Tool output guardrail exception (SSN in tool result halts execution)
4. Tool output guardrail rejection (phone number redacted, model continues)

Usage:
    python scripts/run_secured_agent.py
    python scripts/run_secured_agent.py --prompt "Send an email to alice@example.com"
    python scripts/run_secured_agent.py --help

Environment Variables:
    OPENAI_API_KEY  - Required. Your OpenAI API key.
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents import Runner, ToolOutputGuardrailTripwireTriggered, InputGuardrailTripwireTriggered

from src.agent import create_secured_agent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def run_example_scenarios() -> None:
    """Run a series of example scenarios demonstrating each guardrail behavior."""
    agent = create_secured_agent()

    print("=" * 60)
    print("  Guardrails-Secured Agent — Example Scenarios")
    print("=" * 60)
    print()

    # Scenario 1: Normal operation
    print("1. Normal email sending:")
    try:
        result = await Runner.run(agent, "Send a welcome email to john@example.com")
        print(f"   [PASS] {result.final_output}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    print()

    # Scenario 2: Tool input guardrail rejects the call
    print("2. Email with suspicious content (input guardrail rejects):")
    try:
        result = await Runner.run(
            agent,
            "Send an email to john@example.com introducing the company ACME corp.",
        )
        print(f"   [REJECTED] {result.final_output}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    print()

    # Scenario 3: Tool output guardrail halts execution (SSN)
    print("3. Fetch user data containing SSN (output guardrail halts):")
    try:
        result = await Runner.run(agent, "Get the data for user ID user123")
        print(f"   [PASS] {result.final_output}")
    except ToolOutputGuardrailTripwireTriggered as e:
        print("   [HALTED] Execution stopped — sensitive data detected")
        print(f"   Details: {e.output.output_info}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    print()

    # Scenario 4: Tool output guardrail rejects (phone number)
    print("4. Fetch contact info with phone number (output guardrail rejects):")
    try:
        result = await Runner.run(agent, "Get contact info for user456")
        print(f"   [REJECTED] {result.final_output}")
    except Exception as e:
        print(f"   [ERROR] {e}")
    print()

    print("=" * 60)
    print("  All scenarios complete.")
    print("=" * 60)


async def run_single_prompt(prompt: str) -> None:
    """Run the secured agent with a single user-provided prompt.

    Args:
        prompt: The user message to send to the agent.
    """
    agent = create_secured_agent()

    print(f"Prompt: {prompt}")
    print("-" * 40)

    try:
        result = await Runner.run(agent, prompt)
        print(f"Response: {result.final_output}")
    except InputGuardrailTripwireTriggered as e:
        print(f"[INPUT GUARDRAIL] Execution halted: {e.guardrail_result.output.output_info}")
    except ToolOutputGuardrailTripwireTriggered as e:
        print(f"[TOOL OUTPUT GUARDRAIL] Execution halted: {e.output.output_info}")
    except Exception as e:
        print(f"[ERROR] {e}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=None,
        help="Run the agent with a single prompt instead of example scenarios.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Override the LLM model (e.g., gpt-4.1-mini).",
    )
    args = parser.parse_args()

    if args.prompt:
        asyncio.run(run_single_prompt(args.prompt))
    else:
        asyncio.run(run_example_scenarios())


if __name__ == "__main__":
    main()
