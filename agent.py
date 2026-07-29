from pathlib import Path
from langchain.agents import create_agent  # LangChain's prebuilt agent factory (built on LangGraph)
from langchain_ollama import ChatOllama
# langchain_ollama: the wrapper around a locally running ollama server
# chatOllama: the chat interface, it supports message roles (system, user, assistant, tool)
from langgraph.errors import GraphRecursionError  # raised if agent.invoke hits recursion_limit
from middleware import DuplicateToolCallGuard  # blocks a tool firing 2x with the same args in one turn
from prompts import SYSTEM_PROMPT
from tools import add_task, list_tasks, mark_done, delete_task, change_priority
from trace_log import append_trace_entry

model= ChatOllama(
    model="gemma4:e2b-mlx",
    temperature=0,  # deterministic
)

agent = create_agent(
    model=model,
    tools=[add_task, list_tasks, mark_done, delete_task, change_priority],
    system_prompt=SYSTEM_PROMPT,
    # Fixes the bug where a single message (e.g. "make dinner") caused the
    # model to call add_task 13x in a row within one invoke() -- this guard
    # short-circuits repeat calls with identical args before they reach the
    # real tool. Scoped per-turn (resets each invoke), not a permanent dedup.
    middleware=[DuplicateToolCallGuard()],
)

# Anchor the log file to this file's directory, not the current working
# directory, so it always ends up at ollama_todo_agent/run_log.json
LOG_PATH = Path(__file__).resolve().parent / "run_log.json"


def main() -> None:
    print("Todo agent. Type 'exit' to quit.")
    messages = []  # conversation history

    while True:
        user_input = input("chat> ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            break

        messages.append({"role": "user", "content": user_input})
        prev_len = len(messages)
        # recursion_limit=12 is a hard ceiling on how many LangGraph steps
        # (model call <-> tool call round trips) one turn may take. A normal
        # turn needs ~2-4; the old default of 25 was the only thing that used
        # to stop runaway loops (e.g. change_priority fired ~26x in one turn
        # before this fix). If even the DuplicateToolCallGuard above can't
        # make the model stop, this trips and we fail gracefully instead of
        # silently burning steps or crashing with a raw traceback.
        try:
            result = agent.invoke({"messages": messages}, config={"recursion_limit": 12})
        except GraphRecursionError:
            reply = "Sorry, I got stuck repeating myself on that request. Please try rephrasing it."
            print(reply)
            # Log the failure but deliberately do NOT do `messages = result[...]`
            # here (there is no result) -- messages stays as it was before this
            # turn, so the next turn starts clean instead of carrying forward
            # a garbled partial tool-call sequence.
            append_trace_entry(
                {"user_input": user_input, "reply": reply, "error": "recursion_limit_exceeded"},
                LOG_PATH,
            )
            continue
        messages= result["messages"]

        for m in messages[prev_len:]:
            if getattr(m, "tool_calls", None):
                print(f"  [tool called: {[tc['name'] for tc in m.tool_calls]}]")

        reply = messages[-1].content
        if not reply or not reply.strip():
            tool_results = [m.content for m in messages if m.type == "tool"]
            reply = tool_results[-1] if tool_results else "(the model returned no reply)"
        print(reply)

        append_trace_entry(
            {
                "user_input": user_input,
                "reply": reply,
                "messages": [m.content for m in messages if getattr(m, "content", None)],
            },
            LOG_PATH,
        )


if __name__ == "__main__":
    main()