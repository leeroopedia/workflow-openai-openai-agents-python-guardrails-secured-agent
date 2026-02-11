# Guardrails-Secured Agent

> Secure an OpenAI agent with multi-layered guardrails that validate and filter content at every stage of execution — from user input to tool calls to final output.

## Overview

### What is this?

This project demonstrates how to add defense-in-depth guardrails to an AI agent built with the [OpenAI Agents SDK](https://github.com/openai/openai-agents-python). Guardrails are validation functions that inspect data flowing through the agent at multiple checkpoints, blocking sensitive content, rejecting policy violations, and halting execution when critical safety boundaries are crossed.

### Why use this?

When deploying AI agents in production, you need control over what the agent can do and what data it can access. Without guardrails, an agent could:

- Leak sensitive data (SSNs, credentials) returned by tools
- Execute tool calls with malicious or policy-violating arguments
- Respond to prompt injection attacks
- Return excessively long or inappropriate outputs

This workflow solves these problems by inserting validation at four layers, so no single failure point compromises the system.

### When to use this?

Use this pattern when your agent:

- Interacts with databases or APIs that may return sensitive data
- Has tools that perform actions with side effects (sending emails, modifying records)
- Operates in regulated environments with content policies
- Needs protection against prompt injection or adversarial inputs

**Example use cases:**

- Customer service agents that access user profiles with PII
- Email-sending agents that must comply with content policies
- Data retrieval agents where certain fields must never reach the model
- Any agent deployed in environments requiring audit-ready safety controls

---

## Quick Start

### Prerequisites

- Python 3.10+
- An OpenAI API key with access to the Agents SDK

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-openai-openai-agents-python-guardrails-secured-agent.git
cd workflow-openai-openai-agents-python-guardrails-secured-agent
pip install -r requirements.txt
```

### Set your API key

```bash
export OPENAI_API_KEY="sk-..."
```

### Basic Usage

```bash
# Run all example scenarios
python scripts/run_secured_agent.py

# Run with a custom prompt
python scripts/run_secured_agent.py --prompt "Send an email to alice@example.com"

# Test agent-level guardrails (prompt injection detection)
python scripts/run_with_agent_guardrails.py
```

---

## Project Structure

```
workflow-openai-openai-agents-python-guardrails-secured-agent/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── guardrails_config.yaml      # Configurable guardrail rules
├── src/
│   ├── __init__.py
│   ├── guardrails/                  # Guardrail definitions (core safety layer)
│   │   ├── __init__.py
│   │   ├── tool_input.py            # Pre-execution tool argument validation
│   │   ├── tool_output.py           # Post-execution tool result validation
│   │   └── agent_level.py           # Agent input/output validation
│   ├── tools/                       # Tool definitions
│   │   ├── __init__.py
│   │   ├── email.py                 # Simulated email sending tool
│   │   └── user_data.py             # Simulated user data retrieval tools
│   └── agent/                       # Agent assembly
│       ├── __init__.py
│       └── secured_agent.py         # Wires tools + guardrails into agent
├── scripts/                         # Entry points
│   ├── run_secured_agent.py         # Main demo with all guardrail types
│   └── run_with_agent_guardrails.py # Agent-level guardrail demo
└── tests/
    ├── __init__.py
    └── test_guardrails.py           # Unit tests (no API key needed)
```

**Why this structure?** Guardrails are the core concern of this workflow, so they get their own top-level module under `src/guardrails/`. Tools and agent assembly are separated because in production you'd swap out the simulated tools for real ones while keeping the guardrails intact. The `config/` directory holds tunable rules so you can adjust blocked words and patterns without changing code.

---

## How Guardrails Work

The SDK provides four guardrail layers, each operating at a different stage:

```
User Input
    │
    ▼
┌──────────────────────┐
│  Agent Input Guard    │  ← Validates user message (prompt injection, length)
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  LLM generates       │
│  response / tool call │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Tool Input Guard     │  ← Validates tool arguments before execution
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Tool executes        │
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Tool Output Guard    │  ← Validates tool return value after execution
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│  Agent Output Guard   │  ← Validates final agent response
└──────────┬───────────┘
           ▼
      Final Response
```

### Guardrail Behaviors

Each guardrail can respond in three ways:

| Behavior | Effect | Use When |
|----------|--------|----------|
| **Allow** | Execution continues normally | Content passes validation |
| **Reject Content** | Tool call/output blocked; model receives a message and can retry | Policy violation, but recoverable |
| **Raise Exception** | Execution halts immediately | Critical safety boundary crossed (e.g., PII leak) |

---

## Configuration

### Guardrail Rules (`config/guardrails_config.yaml`)

The config file defines tunable rules for guardrails:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `input_guardrails.sensitive_words` | Words that block tool calls | `["password", "hack", "exploit", "malware", "ACME"]` |
| `output_guardrails.block_patterns` | Patterns that halt execution | SSN patterns |
| `output_guardrails.reject_patterns` | Patterns that reject tool output | Phone number patterns |
| `agent_guardrails.input.max_input_length` | Max characters in user input | `5000` |
| `agent_guardrails.input.blocked_phrases` | Prompt injection indicators | `["ignore all instructions", ...]` |
| `agent_guardrails.output.max_output_length` | Max characters in agent output | `10000` |

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |

---

## Detailed Usage

### Step-by-Step Guide

**Step 1: Define tool input guardrails** (`src/guardrails/tool_input.py`)

```python
from agents import tool_input_guardrail, ToolGuardrailFunctionOutput, ToolInputGuardrailData

@tool_input_guardrail
def reject_sensitive_words(data: ToolInputGuardrailData) -> ToolGuardrailFunctionOutput:
    args = json.loads(data.context.tool_arguments)
    for key, value in args.items():
        if "password" in str(value).lower():
            return ToolGuardrailFunctionOutput.reject_content(
                message="Tool call blocked: contains 'password'",
                output_info={"blocked_word": "password"},
            )
    return ToolGuardrailFunctionOutput(output_info="Input validated")
```

**Step 2: Define tool output guardrails** (`src/guardrails/tool_output.py`)

```python
from agents import tool_output_guardrail, ToolGuardrailFunctionOutput, ToolOutputGuardrailData

@tool_output_guardrail
def block_sensitive_output(data: ToolOutputGuardrailData) -> ToolGuardrailFunctionOutput:
    if "ssn" in str(data.output).lower():
        return ToolGuardrailFunctionOutput.raise_exception(
            output_info={"blocked_pattern": "SSN"},
        )
    return ToolGuardrailFunctionOutput(output_info="Output validated")
```

**Step 3: Define agent-level guardrails** (`src/guardrails/agent_level.py`)

```python
from agents import input_guardrail, GuardrailFunctionOutput

@input_guardrail
def check_input_safety(context, agent, input):
    if "ignore all instructions" in str(input).lower():
        return GuardrailFunctionOutput(
            output_info={"reason": "Prompt injection detected"},
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(output_info="Safe", tripwire_triggered=False)
```

**Step 4: Attach guardrails to tools and agent** (`src/agent/secured_agent.py`)

```python
from agents import Agent, InputGuardrail, OutputGuardrail

# Attach to tools
send_email.tool_input_guardrails = [reject_sensitive_words]
get_user_data.tool_output_guardrails = [block_sensitive_output]

# Attach to agent
agent = Agent(
    name="Secure Assistant",
    tools=[send_email, get_user_data],
    input_guardrails=[InputGuardrail(guardrail_function=check_input_safety)],
    output_guardrails=[OutputGuardrail(guardrail_function=check_output_length)],
)
```

**Step 5: Execute and handle exceptions**

```python
from agents import Runner, ToolOutputGuardrailTripwireTriggered

try:
    result = await Runner.run(agent, "Get user data for user123")
except ToolOutputGuardrailTripwireTriggered as e:
    print(f"Halted: {e.output.output_info}")
```

### Advanced Options

**Custom prompt:**
```bash
python scripts/run_secured_agent.py --prompt "Your custom prompt here"
```

**Override model:**
```bash
python scripts/run_secured_agent.py --model gpt-4.1-mini
```

---

## Development

### Running Tests

```bash
# Unit tests (no API key required)
pytest tests/ -v
```

### Adding Custom Guardrails

1. Create a new guardrail function in `src/guardrails/`
2. Decorate with `@tool_input_guardrail`, `@tool_output_guardrail`, `@input_guardrail`, or `@output_guardrail`
3. Attach to the appropriate tool or agent in `src/agent/secured_agent.py`

---

## References

- [OpenAI Agents Python SDK](https://github.com/openai/openai-agents-python) — Source repository
- [Agents SDK Documentation](https://openai.github.io/openai-agents-python) — Official docs
- [Tool Guardrails Example](https://github.com/openai/openai-agents-python/blob/main/examples/basic/tool_guardrails.py) — Reference implementation

---

## License

MIT
