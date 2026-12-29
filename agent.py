from openai import OpenAI
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionMessageToolCallParam,
)

from tools import TOOLS, run_tool

MAX_TOOL_ROUNDS = 5
MAX_TOOL_ROUNDS_MESSAGE = (
    "I couldn't complete this request within the tool-call limit. Please try again."
)
EMPTY_RESPONSE_MESSAGE = "I couldn't generate a response. Please try again."
ASSISTANT_LABEL = "🤖 AI: "

def _stream_response(
    client: OpenAI,
    model: str,
    messages: list[ChatCompletionMessageParam],
) -> tuple[str, list[dict[str, str]]]:
    stream = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        stream=True,
    )

    response_parts: list[str] = []
    tool_calls: dict[int, dict[str, str]] = {}
    response_started = False

    with stream:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            if delta.content:
                if not response_started:
                    print(ASSISTANT_LABEL, end="", flush=True)
                    response_started = True
                print(delta.content, end="", flush=True)
                response_parts.append(delta.content)

            for tool_call_delta in delta.tool_calls or []:
                tool_call = tool_calls.setdefault(
                    tool_call_delta.index,
                    {"id": "", "name": "", "arguments": ""},
                )

                if tool_call_delta.id:
                    tool_call["id"] = tool_call_delta.id

                if tool_call_delta.function:
                    if tool_call_delta.function.name:
                        tool_call["name"] += tool_call_delta.function.name
                    if tool_call_delta.function.arguments:
                        tool_call["arguments"] += tool_call_delta.function.arguments

    if response_started:
        print()

    completed_tool_calls = [tool_calls[index] for index in sorted(tool_calls)]
    for tool_call in completed_tool_calls:
        if not tool_call["id"] or not tool_call["name"]:
            raise RuntimeError("The model returned an incomplete tool call.")

    return "".join(response_parts), completed_tool_calls


def _build_tool_call_payload(
    tool_calls: list[dict[str, str]],
) -> list[ChatCompletionMessageToolCallParam]:
    return [
        {
            "id": tool_call["id"],
            "type": "function",
            "function": {
                "name": tool_call["name"],
                "arguments": tool_call["arguments"],
            },
        }
        for tool_call in tool_calls
    ]


def run_agent(
    client: OpenAI,
    model: str,
    messages: list[ChatCompletionMessageParam],
) -> str:
    for _ in range(MAX_TOOL_ROUNDS):
        response_text, tool_calls = _stream_response(client, model, messages)

        if not tool_calls:
            final_response = response_text or EMPTY_RESPONSE_MESSAGE
            if not response_text:
                print(f"{ASSISTANT_LABEL}{final_response}")
            messages.append({"role": "assistant", "content": final_response})
            return final_response

        assistant_message: ChatCompletionAssistantMessageParam = {
            "role": "assistant",
            "content": response_text or None,
            "tool_calls": _build_tool_call_payload(tool_calls),
        }
        messages.append(assistant_message)

        for tool_call in tool_calls:
            result = run_tool(tool_call["name"], tool_call["arguments"])
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": result,
                }
            )

    print(f"{ASSISTANT_LABEL}{MAX_TOOL_ROUNDS_MESSAGE}")
    messages.append({"role": "assistant", "content": MAX_TOOL_ROUNDS_MESSAGE})
    return MAX_TOOL_ROUNDS_MESSAGE
