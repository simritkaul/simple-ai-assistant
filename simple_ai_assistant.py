import os

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from openai.types.chat import ChatCompletionMessageParam

from agent import ASSISTANT_LABEL, run_agent

API_KEY_ENV_VAR = "API_KEY"
MODEL_ENV_VAR = "MODEL"
BASE_URL_ENV_VAR = "BASE_URL"

SYSTEM_PROMPT = (
    "You are a helpful, accurate, and respectful AI assistant. "
    "Answer the user's request clearly and directly. If you are unsure, say so "
    "rather than making up facts. Ask a clarifying question when needed. Use "
    "available tools when they help, and be honest about what you have and "
    "have not done. Keep responses concise by default; provide more detail "
    "when the user asks or the task requires it."
)

EXIT_COMMANDS = frozenset({"exit", "bye", "quit"})
USER_PROMPT = "\nSimrit: "
API_ERROR_MESSAGE = "The assistant request failed. Please try again."

def _load_client_and_model() -> tuple[OpenAI, str]:
    load_dotenv()

    api_key = os.getenv(API_KEY_ENV_VAR)
    model = os.getenv(MODEL_ENV_VAR)
    if not api_key:
        raise RuntimeError(f"Set {API_KEY_ENV_VAR} in the environment or .env file.")
    if not model:
        raise RuntimeError(f"Set {MODEL_ENV_VAR} in the environment or .env file.")

    client = OpenAI(
        api_key=api_key,
        base_url=os.getenv(BASE_URL_ENV_VAR),
    )
    return client, model


def main() -> None:
    client, model = _load_client_and_model()

    conversation_history: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    try:
        while True:
            try:
                user_input = input(USER_PROMPT)
            except EOFError:
                break

            if user_input.strip().casefold() in EXIT_COMMANDS:
                break
            if not user_input.strip():
                continue

            turn_messages: list[ChatCompletionMessageParam] = [
                *conversation_history,
                {"role": "user", "content": user_input},
            ]

            try:
                run_agent(client, model, turn_messages)
            except OpenAIError:
                print(f"{ASSISTANT_LABEL}{API_ERROR_MESSAGE}")
                continue

            conversation_history = turn_messages
    except KeyboardInterrupt:
        print("\nInterrupted.")


if __name__ == "__main__":
    main()
