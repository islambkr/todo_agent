from pathlib import Path
from langchain.agents import create_agent  # LangChain's prebuilt agent factory (built on LangGraph)
from langchain_ollama import ChatOllama
# langchain_ollama: the wrapper around a locally running ollama server
# chatOllama: the chat interface, it supports message roles (system, user, assistant, tool)
from prompts import SYSTEM_PROMPT
from tools import add_task, list_tasks, mark_done, delete_task
from trace_log import append_trace_entry

model= ChatOllama(
    model="gemma4:e2b-mlx",
    temperature=0,  # deterministic
)

agent = create_agent(
    model=model,
    tools=[add_task, list_tasks, mark_done, delete_task],
    system_prompt=SYSTEM_PROMPT,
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
        result= agent.invoke({"messages": messages})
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