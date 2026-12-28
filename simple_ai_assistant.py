import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

from tools import TOOLS, run_tool
from Utilities.utilities import log

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

messages = []

MAX_STEPS = 5

# system prompts
# messages.append(
#     {
#         "role": "system",
#         "content": "You are a senior software engineer with first-principles thinking and clear fundamentals. You always answer questions in a way that the other person understands it really well.",
#     }
# )
messages.append(
    {"role": "system", "content": "You will always reply in consise words."}
)

exit_commands = ["exit", "bye", "quit"]
"""List of commands a user can type to quit the session."""

while True:
    user_input = input("\nSimrit: ")

    if user_input.lower() in exit_commands:
        break

    messages.append({"role": "user", "content": user_input})

    # Chained Tool Calling
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"), messages=messages, tools=TOOLS
        )

        ai_message = response.choices[0].message

        if not ai_message.tool_calls:
            break

        log(f"Step {step + 1}: model requested {len(ai_message.tool_calls)} tool calls")

        messages.append(ai_message)

        for tool_call in ai_message.tool_calls:
            res = run_tool(tool_call)

            messages.append(
                {"role": "tool", "tool_id": tool_call.id, "content": str(res)}
            )
    else:
        fallback = "Sorry I was not able to provide an answer"
        messages.append({"role": "assistant", "content": fallback})
        continue

    messages.append(ai_message)
    print("AI: " + (ai_message.content or ""))
