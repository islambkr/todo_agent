
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from prompts import SYSTEM_PROMPT
from tools import add_task, list_tasks, mark_done, delete_task

model = ChatOllama(
    model="gemma4:e2b-mlx",
    temperature=0,
)

agent = create_agent(
    model=model,
    tools=[add_task, list_tasks, mark_done, delete_task],
    system_prompt=SYSTEM_PROMPT,
)

def main() -> None:
    print("Todo agent. Type 'exit' to quit")
    messages = []

    while True:
        user_input = input("chat> ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            break
        messages.append({"role": "user", "content": user_input})

    
        prev_len= len(messages)
        result= agent.invoke({"messages": messages})
        messages= result["messages"]

        # Show which tools the model called this turn — this is what goes
        # in run_log.md under "Tool behavior observed".
        for m in messages[prev_len:]:
            if getattr(m, "tool_calls", None):
                print(f"  [tool called: {[tc['name'] for tc in m.tool_calls]}]")

        # Small models (gemma included) sometimes return an EMPTY final
        # message after a tool call instead of explaining the result. When
        # that happens, fall back to showing the last tool result directly
        # so the user always gets an answer.
        reply= messages[-1].content
        if not reply:
            tool_results= [m.content for m in messages if m.type=="tool"]
            reply= tool_results[-1] if tool_results else "(the model returned no reply)"
        print(reply)

if __name__ == "__main__":
    main()