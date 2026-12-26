import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOL_NAME_MAP, TOOLS

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

messages = []

# system prompts
# messages.append(
#     {
#         "role": "system",
#         "content": "You are a senior software engineer with first-principles thinking and clear fundamentals. You always answer questions in a way that the other person understands it really well.",
#     }
# )

exit_commands = ["exit", "bye", "quit"]
"""List of commands a user can type to quit the session."""

while True:
    user_input = input("\nSimrit: ")

    if user_input.lower() in exit_commands:
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=os.getenv("MODEL"), messages=messages, tools=TOOLS
    )

    ai_message = response.choices[0].message

    if ai_message.tool_calls:
        messages.append(ai_message)

        for tool_call in ai_message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments or "{}")

            fn = TOOL_NAME_MAP[func_name]
            res = fn(**func_args)

            messages.append(
                {"role": "tool", "tool_id": tool_call.id, "content": str(res)}
            )

    response = client.chat.completions.create(
        model=os.getenv("MODEL"), messages=messages
    )

    ai_message = response.choices[0].message

    messages.append(ai_message)
    print("AI: " + ai_message.content)
