from langchain.agents.middleware.types import AgentMiddleware, ToolCallRequest
from langchain_core.messages import ToolMessage

class DuplicateToolCallGuard(AgentMiddleware):
    """Blocks a tool from running more than once with identical arguments
    within a single agent.invoke() call, and caps how many times any single
    tool name may run per turn even with varying arguments.

    Small local tool-calling models don't reliably notice a tool call already
    succeeded and can re-emit the same call many times in one turn instead of
    replying (e.g. add_task("make dinner") fired 13x in one turn). This is a
    code-level backstop for that, scoped to one user turn via before_agent.
    """

    def __init__(self, *, max_calls_per_tool: int = 3) -> None:
        super().__init__()
        self.max_calls_per_tool = max_calls_per_tool
        self._seen_calls: set[tuple[str, tuple]] = set()
        self._call_counts: dict[str, int] = {}

    def before_agent(self, state, runtime) -> None:
        # Reset per turn -- the same middleware instance is reused for every
        # agent.invoke() in the CLI loop, but dedup must not persist forever
        # (a later, separate turn should be free to re-add "make dinner").
        self._seen_calls = set()
        self._call_counts = {}
        return None

    def wrap_tool_call(self, request: ToolCallRequest, handler):
        tool_name = request.tool_call["name"]
        args = request.tool_call.get("args", {}) or {}
        call_key = (tool_name, tuple(sorted(args.items())))

        if call_key in self._seen_calls:
            return ToolMessage(
                content=(
                    f"'{tool_name}' was already called with these exact "
                    "arguments earlier in this turn. Do not call it again "
                    "-- reply to the user now."
                ),
                tool_call_id=request.tool_call["id"],
            )

        if self._call_counts.get(tool_name, 0) >= self.max_calls_per_tool:
            return ToolMessage(
                content=(
                    f"'{tool_name}' has already been called "
                    f"{self.max_calls_per_tool} times this turn. Stop "
                    "calling it and reply to the user now."
                ),
                tool_call_id=request.tool_call["id"],
            )

        self._seen_calls.add(call_key)
        self._call_counts[tool_name] = self._call_counts.get(tool_name, 0) + 1
        return handler(request)