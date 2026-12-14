import asyncio
import json
import os

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from openai import AsyncOpenAI
from pydantic import AnyUrl

load_dotenv()


async def main():
    query = input("Enter banking query: ")
    async with streamable_http_client("http://localhost:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session, AsyncOpenAI() as ai:
            await session.initialize()
            tool_list = await session.list_tools()
            tools = [{
                "type": "function",
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.inputSchema,
                "strict": False,
            } for tool in tool_list.tools]

            # The client explicitly reads a resource and requests a prompt.
            resource = await session.read_resource(AnyUrl("banking://guide"))
            prompt = await session.get_prompt("banking_assistant")
            instructions = resource.contents[0].text + "\n" + prompt.messages[0].content.text
            instructions += "\nIf a human declines an action, report cancellation and do not retry it."
            history = [{"role": "user", "content": query}]

            # Let the model call tools, read their results, and then answer.
            for turn in range(6):
                response = await ai.responses.create(
                    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                    instructions=instructions,
                    input=history,
                    tools=tools,
                    parallel_tool_calls=False,
                    tool_choice="none" if turn == 5 else "auto",
                )
                history.extend(response.output)
                calls = [item for item in response.output if item.type == "function_call"]
                if not calls:
                    print(response.output_text)
                    break
                for call in calls:
                    print(f"TOOL: {call.name} {call.arguments}")
                    arguments = json.loads(call.arguments)
                    approved = True
                    if call.name == "block_card":
                        print(f"Card: {arguments['card_id']}")
                        print(f"Reason: {arguments.get('reason', 'requested')}")
                        approved = input("Approve this action? [y/N]: ").strip().lower() == "y"

                    if approved:
                        result = await session.call_tool(call.name, arguments)
                        output = result.content[0].text
                    else:
                        output = "Human declined. The card was not blocked. Do not retry this action."
                    history.append({
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": output,
                    })


if __name__ == "__main__":
    asyncio.run(main())
