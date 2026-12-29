import os
from types import SimpleNamespace

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

from tools import TOOLS, run_tool
from Utilities.utilities import log

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

messages = []

MAX_STEPS = 5

SYSTEM_PROMPT = """You are a helpful, accurate, and respectful AI assistant.
Answer the user's request clearly and directly. If you are unsure, say so rather than making up facts. Ask a clarifying question when needed. Use available tools when they help, and be honest about what you have and have not done. Keep responses concise by default; provide more detail when the user asks or the task requires it."""

# system prompts
messages.append({"role": "system", "content": SYSTEM_PROMPT})

exit_commands = ["exit", "bye", "quit"]
"""List of commands a user can type to quit the session."""


def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"), messages=history, tools=TOOLS, stream=True
    )

    full_response = ""
    calls = {}
    role_label_printed = False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            # Content streaming
            if delta.content:
                if not role_label_printed:
                    print("🤖 AI: ", end="", flush=True)
                    role_label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            # Tool calls
            for tc in delta.tool_calls or []:
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None, function=SimpleNamespace(name="", arguments="")
                    ),
                )

                if tc.id:
                    obj.id = tc.id

                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name

                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\n Response generation was interrupted.")
        calls = {}

    if role_label_printed:
        print()  # Move to a new line after assistant's response

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list


def build_tool_calls_payload(tool_calls):
    """
    Converts our collected tool calls into the dict format that the API expects inside an assistant message.
    """

    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        }

        payload.append(tool_call_dict)

    return payload


while True:
    user_input = input("\nSimrit: ")

    if user_input.lower() in exit_commands:
        break

    messages.append({"role": "user", "content": user_input})

    # Chained Tool Calling
    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {step + 1}: model requested {len(tool_calls)} tool calls")

        messages.append(
            {
                "role": "assistant",
                "content": full_response,
                "tool_calls": build_tool_calls_payload(tool_calls),
            }
        )

        for tool_call in tool_calls:
            res = run_tool(tool_call)

            messages.append(
                {"role": "tool", "tool_id": tool_call.id, "content": str(res)}
            )

    else:
        fallback = "Sorry I was not able to provide an answer"
        messages.append({"role": "assistant", "content": fallback})
        continue
