from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.mcp_tool import McpTool  # Check if this exists in your ADK version
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StreamableHTTPConnectionParams,
)
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset

import os

def read_file_to_string(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        contents = f.read()
    return contents

INSTRUCTION = read_file_to_string(os.path.join(os.path.dirname(__file__), "baseball_instructions.md"))

mcp_http_url = "http://localhost:8001/mcp"
http_params = StreamableHTTPConnectionParams(
    url = mcp_http_url,
    headers = {}  # optional
)

toolset = MCPToolset(
        connection_params = http_params,
    )

root_agent = Agent(
    name="baseball_agent",
    model=LiteLlm(model="anthropic/claude-3-5-haiku-20241022"),  # LiteLLM format
    description="You are a modern day witch who grants wishes to people who seek your help",
    instruction=INSTRUCTION,
    tools=[toolset]
)