"""Base agent class with Claude CLI integration."""

import subprocess
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Generator

from backend.config import settings


@dataclass
class AgentResponse:
    agent_name: str
    content: str
    sources: list[dict] = field(default_factory=list)
    reasoning_trace: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return {
            "agent_name": self.agent_name,
            "content": self.content,
            "sources": self.sources,
            "reasoning_trace": self.reasoning_trace,
            "timestamp": self.timestamp,
        }


def _build_claude_cmd_and_env(prompt: str, system_prompt: str, model: str = None):
    """Build the command and environment for Claude CLI calls."""
    full_prompt = prompt
    if system_prompt:
        full_prompt = f"<system>\n{system_prompt}\n</system>\n\n{prompt}"
    model = model or settings.CLAUDE_MODEL
    env = os.environ.copy()
    env.pop("CLAUDECODE", None)
    cmd = ["claude", "--print", "--model", model]
    return cmd, full_prompt, env


def call_claude(prompt: str, system_prompt: str = "", model: str = None) -> str:
    """Call Claude via CLI subprocess (blocking, returns full response)."""
    cmd, full_prompt, env = _build_claude_cmd_and_env(prompt, system_prompt, model)
    try:
        result = subprocess.run(
            cmd,
            input=full_prompt,
            capture_output=True,
            text=True,
            timeout=settings.CLAUDE_CLI_TIMEOUT,
            encoding="utf-8",
            env=env,
        )
        if result.returncode != 0:
            return f"[Claude CLI Error] {result.stderr.strip()}"
        return result.stdout.strip()
    except subprocess.TimeoutExpired:
        return "[Error] Claude CLI timed out."
    except FileNotFoundError:
        return "[Error] Claude CLI not found. Make sure 'claude' is in PATH."


def call_claude_stream(prompt: str, system_prompt: str = "", model: str = None) -> Generator[str, None, None]:
    """Call Claude via CLI subprocess and yield output chunks as they arrive."""
    cmd, full_prompt, env = _build_claude_cmd_and_env(prompt, system_prompt, model)
    try:
        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=env,
        )
        proc.stdin.write(full_prompt)
        proc.stdin.close()

        for line in proc.stdout:
            yield line
        proc.wait(timeout=settings.CLAUDE_CLI_TIMEOUT)
    except subprocess.TimeoutExpired:
        proc.kill()
        yield "[Error] Claude CLI timed out."
    except FileNotFoundError:
        yield "[Error] Claude CLI not found. Make sure 'claude' is in PATH."


class BaseAgent:
    name: str = "base"
    system_prompt: str = ""

    def __init__(self):
        self.conversation_log: list[dict] = []

    def _log(self, event_type: str, content: str, metadata: dict = None):
        entry = {
            "agent": self.name,
            "event_type": event_type,
            "content": content,
            "metadata": metadata or {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.conversation_log.append(entry)
        return entry

    def query(self, question: str, context: str = "") -> AgentResponse:
        raise NotImplementedError

    def get_log(self) -> list[dict]:
        return self.conversation_log

    def clear_log(self):
        self.conversation_log = []
