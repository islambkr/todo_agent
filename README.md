# Ollama Todo Agent — AI-TUTOR-WP-002

A tiny command-line todo-list agent built to learn the agent loop:
**user request → model decision → tool call → state change → final answer.**

The model never touches the task list directly. Four LangChain tools own the
state; the model only decides which tool to call and how to explain the result.

## Stack

- A local [Ollama](https://ollama.com) model, used through `ChatOllama`
- LangChain `create_agent` with four `@tool` functions
- In-memory state only — tasks are gone when the program exits
- JSON-based trace logging for each interaction

## Project layout

- `agent.py` — model wiring, CLI loop, and trace logging integration
- `tools.py` — `add_task`, `list_tasks`, `mark_done`, and `delete_task`
- `state.py` — `Task` / `TodoState` dataclasses and the global `STATE`
- `prompts.py` — the system prompt used to guide the model
- `trace_log.py` — helper functions for appending and loading JSON trace logs
- `tests/test_trace_log.py` — regression test for the JSON logger
- `run_log.json` — conversation trace stored as JSON

## Requirements

- Python **3.10+** (developed on 3.12)
- Ollama installed, with a model that supports tool calling
- This project uses `gemma4:e2b-mlx`

## Setup

```bash
ollama pull gemma4:e2b-mlx

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

To use a different local model, change the `model=` name in `agent.py`
(it must support tool calling).

## Run

```bash
python agent.py
```

Then talk to it in plain language — you never need to know the tool names:

```text
Add a task to read the LangChain agents docs.
Add call mentor tomorrow with high priority.
Show my tasks.
Mark the documentation task done.
Delete the call mentor task.
What remains?
```

Type `exit` to quit. Each interaction is appended to `run_log.json` as a JSON entry.

## Test

```bash
python -m pytest -q
```