"""
Smart Meal Planning Assistant

A multi-agent system for meal planning using Google Search.
"""

# Import agents when package is imported
# Use lazy imports to avoid circular dependencies
__version__ = "1.0.0"

def get_root_agent():
    """Get the root meal planning coordinator agent."""
    from .agent import root_agent
    return root_agent

def get_production_runner():
    """Get the production runner with session and memory services."""
    from .agent import production_runner
    return production_runner

__all__ = [
    "get_root_agent",
    "get_production_runner",
    "__version__"
]

