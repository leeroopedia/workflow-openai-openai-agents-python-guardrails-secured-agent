"""Agent assembly module: attaches guardrails to tools and creates the secured agent."""

from src.agent.secured_agent import create_secured_agent

__all__ = ["create_secured_agent"]
