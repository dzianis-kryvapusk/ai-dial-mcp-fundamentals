import asyncio
import json
import os

from dotenv import load_dotenv

from agent.dial_client import DialClient
from agent.mcp_client import MCPClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT

load_dotenv()


MCP_SERVER = "http://localhost:8005/mcp"
# MCP_SERVER = "https://remote.mcpservers.org/fetch/mcp"

async def main():
    async with MCPClient(mcp_server_url=MCP_SERVER) as mcp_client:
        print("=== Available Resources ===")
        resources = await mcp_client.get_resources()
        for i, resource in enumerate(resources):
            print(f"{i+1}: {resource.name}\n{resource.json(exclude_none=True)}\n")

        print("=== Available Tools ===")
        tools = await mcp_client.get_tools()
        for i, tool in enumerate(tools):
            print(f"{i+1}: {tool.get("function").get("name")}\n{json.dumps(tool, indent=3)}\n")

        dial_client = DialClient(
            api_key=os.getenv("DIAL_API_KEY"),
            endpoint="https://ai-proxy.lab.epam.com",
            tools=tools,
            mcp_client=mcp_client
        )

        messages: list[Message] = [
            Message(
                role=Role.SYSTEM,
                content=SYSTEM_PROMPT
            )
        ]

        print("=== Available Prompts ===")
        prompts = await mcp_client.get_prompts()
        for i, prompt in enumerate(prompts):
            print(f"{i+1}: {prompt.json(exclude_none=True)}\n")
            content = await mcp_client.get_prompt(prompt.name)
            print(f"content: {content}\n")
            messages.append(
                Message(
                    role=Role.USER,
                    content=f"## Prompt provided by MCP server:\n{prompt.description}\n{content}"
                )
            )

        print("Type your query or 'exit' to exit.")
        while True:
            user_input = input("\n> ").strip()
            if user_input.lower() == 'exit':
                break

            messages.append(
                Message(
                    role=Role.USER,
                    content=user_input
                )
            )

            ai_message: Message = await dial_client.get_completion(messages)
            messages.append(ai_message)


if __name__ == "__main__":
    asyncio.run(main())
