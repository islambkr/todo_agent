from typing import Any

from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

from middleware import DuplicateToolCallGuard
from state import STATE, Task
from tools import add_task, list_tasks, mark_done, delete_task, change_priority


class _FakeToolCallingModel(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs: Any):
        return self


def _build_agent(responses):
    return create_agent(
        model=_FakeToolCallingModel(responses=responses),
        tools=[add_task, list_tasks, mark_done, delete_task, change_priority],
        system_prompt="test",
        middleware=[DuplicateToolCallGuard()],
    )


def test_guard_blocks_immediate_duplicate_call():
    guard = DuplicateToolCallGuard()

    class _Request:
        tool_call = {"name": "add_task", "args": {"title": "make dinner"}, "id": "1"}

    calls = []
    handler = lambda req: calls.append(req) or "ran"

    first = guard.wrap_tool_call(_Request(), handler)
    second = guard.wrap_tool_call(_Request(), handler)

    assert first == "ran"
    assert len(calls) == 1
    assert second.content.startswith("'add_task' was already called")


def test_duplicate_add_task_calls_create_only_one_task():
    STATE.tasks.clear()
    STATE.next_id = 1
    responses = [
        AIMessage(
            content="",
            tool_calls=[{"name": "add_task", "args": {"title": "make dinner"}, "id": f"a{i}"}],
        )
        for i in range(13)
    ]
    responses.append(AIMessage(content="Added task: make dinner."))
    agent = _build_agent(responses)
    agent.invoke(
        {"messages": [{"role": "user", "content": "make dinner"}]},
        config={"recursion_limit": 40},
    )
    assert len(STATE.tasks) == 1
    assert STATE.tasks[0].title == "make dinner"


def test_repeated_change_priority_only_applies_once():
    STATE.tasks.clear()
    STATE.next_id = 1
    STATE.tasks.append(Task(id=1, title="buy milk", priority="normal"))
    responses = [
        AIMessage(
            content="",
            tool_calls=[{"name": "change_priority", "args": {"task_id": 1, "priority": "high"}, "id": f"c{i}"}],
        )
        for i in range(26)
    ]
    responses.append(AIMessage(content="Priority updated."))
    agent = _build_agent(responses)
    agent.invoke(
        {"messages": [{"role": "user", "content": "its actually urgent"}]},
        config={"recursion_limit": 60},
    )
    assert STATE.tasks[0].priority == "high"
