# Simple AI Assistant

A small command-line AI assistant written in Python. It sends conversation
messages to an OpenAI-compatible chat completions API, streams the response, and
can call a few local Python tools.

## Features

- Answers questions using the configured model.
- Gets the current local time.
- Looks up weather for a requested city using [wttr.in](https://wttr.in).
- Returns the configured-in-code current and home city values.
- Keeps conversation history in memory for the current run.

## Requirements

- Python 3.9 or newer
- An API key and model name for an OpenAI-compatible chat completions endpoint
- Internet access for model requests and weather lookups

Install the dependencies in a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install openai python-dotenv requests
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Configuration

Create a `.env` file in the project root:

```dotenv
API_KEY=your-api-key
MODEL=your-model-name

# Optional; use this for a compatible non-default API endpoint.
BASE_URL=

# Optional; set exactly to True to print tool logs.
DEBUG=False
```

`.env` is ignored by Git. Do not commit API keys or other secrets.

## Run

```bash
python simple_ai_assistant.py
```

Enter a prompt when asked. Type `exit`, `bye`, or `quit` to end the session.

## Tool logging

Tool logs are disabled unless `DEBUG=True`. When enabled, the assistant prints
the requested tool and its arguments, followed by the result, for example:

```text
🔧 get_city_weather({'city': 'Paris'})
  ↳ Paris: 🌦 +18°C
```

Tool arguments and results may contain user-provided or personal information;
leave debug logging disabled when you do not want that data displayed.

## Project structure

```text
simple_ai_assistant.py   # CLI, environment configuration, and system prompt
agent.py                 # Streaming response and tool-call loop
tools.py                 # Tool schemas, implementations, and dispatch
Utilities/utilities.py   # DEBUG-gated colored log helper
```

The current and home city values are constants near the top of `tools.py`.
Update them there if you want the location tools to return different values.
