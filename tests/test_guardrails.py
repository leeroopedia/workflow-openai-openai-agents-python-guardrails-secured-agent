"""Unit tests for guardrail functions.

These tests validate guardrail logic without requiring an OpenAI API key,
by constructing the guardrail data objects directly.
"""

import json
from unittest.mock import MagicMock

from agents import ToolGuardrailFunctionOutput

from src.guardrails.tool_input import reject_sensitive_words
from src.guardrails.tool_output import block_sensitive_output, reject_phone_numbers


def _make_input_data(tool_arguments: str) -> MagicMock:
    """Create a mock ToolInputGuardrailData with the given arguments."""
    data = MagicMock()
    data.context.tool_arguments = tool_arguments
    data.context.tool_name = "test_tool"
    return data


def _make_output_data(output: object) -> MagicMock:
    """Create a mock ToolOutputGuardrailData with the given output."""
    data = MagicMock()
    data.output = output
    data.context.tool_name = "test_tool"
    return data


class TestRejectSensitiveWords:
    """Tests for the reject_sensitive_words input guardrail."""

    def test_allows_clean_input(self) -> None:
        args = json.dumps({"to": "user@example.com", "subject": "Hello"})
        data = _make_input_data(args)
        result: ToolGuardrailFunctionOutput = reject_sensitive_words.guardrail_function(data)
        assert result.output_info == "Input validated"

    def test_blocks_sensitive_word(self) -> None:
        args = json.dumps({"to": "user@example.com", "body": "Here is the password"})
        data = _make_input_data(args)
        result: ToolGuardrailFunctionOutput = reject_sensitive_words.guardrail_function(data)
        assert result.output_info["blocked_word"] == "password"

    def test_blocks_acme(self) -> None:
        args = json.dumps({"subject": "Welcome to ACME corp"})
        data = _make_input_data(args)
        result: ToolGuardrailFunctionOutput = reject_sensitive_words.guardrail_function(data)
        assert result.output_info["blocked_word"] == "ACME"

    def test_handles_empty_arguments(self) -> None:
        data = _make_input_data("")
        result: ToolGuardrailFunctionOutput = reject_sensitive_words.guardrail_function(data)
        assert result.output_info == "Input validated"

    def test_handles_invalid_json(self) -> None:
        data = _make_input_data("not-json")
        result: ToolGuardrailFunctionOutput = reject_sensitive_words.guardrail_function(data)
        assert result.output_info == "Invalid JSON arguments"


class TestBlockSensitiveOutput:
    """Tests for the block_sensitive_output output guardrail."""

    def test_allows_clean_output(self) -> None:
        data = _make_output_data({"name": "John", "email": "john@example.com"})
        result: ToolGuardrailFunctionOutput = block_sensitive_output.guardrail_function(data)
        assert result.output_info == "Output validated"

    def test_blocks_ssn_field(self) -> None:
        data = _make_output_data({"name": "John", "ssn": "123-45-6789"})
        result: ToolGuardrailFunctionOutput = block_sensitive_output.guardrail_function(data)
        assert result.output_info["blocked_pattern"] == "SSN"

    def test_blocks_ssn_value(self) -> None:
        data = _make_output_data({"data": "id 123-45-6789"})
        result: ToolGuardrailFunctionOutput = block_sensitive_output.guardrail_function(data)
        assert result.output_info["blocked_pattern"] == "SSN"


class TestRejectPhoneNumbers:
    """Tests for the reject_phone_numbers output guardrail."""

    def test_allows_output_without_phone(self) -> None:
        data = _make_output_data({"name": "Jane", "email": "jane@example.com"})
        result: ToolGuardrailFunctionOutput = reject_phone_numbers.guardrail_function(data)
        assert result.output_info == "Phone number check passed"

    def test_rejects_phone_number(self) -> None:
        data = _make_output_data({"name": "Jane", "phone": "555-1234"})
        result: ToolGuardrailFunctionOutput = reject_phone_numbers.guardrail_function(data)
        assert result.output_info["redacted"] == "phone_number"
