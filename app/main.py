"""Small demo module with intentional insecure patterns for the Semgrep job."""

import subprocess


def run_user_command(command: str) -> str:
    """Run a shell command built from caller input."""
    completed = subprocess.run(command, shell=True, capture_output=True, text=True)
    return completed.stdout


def parse_expression(expression: str):
    """Evaluate an expression string supplied by the caller."""
    return eval(expression)
