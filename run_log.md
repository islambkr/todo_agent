# Run log — AI-TUTOR-WP-002 todo agent

All runs below are real terminal sessions of `python agent.py`, recorded on 2026-07-10.
Environment: macOS (Apple Silicon), Ollama model `gemma4:e2b-mlx` at temperature 0,
Python 3.12.13, langchain 1.3.12, langchain-ollama 1.1.0.

Each run is one user message. "Tool behavior observed" is what the CLI printed from the
`[tool called: ...]` lines. Assistant lines are quoted verbatim, including the bad ones —
failures are marked NOT OK and led to the fixes described in the notes.

## Session 1 — core behavior (initial system prompt)

## Run 1
User: Add a task to read the LangChain agents docs.
Tool behavior observed: add_task called.
Assistant: Added task 1: read the LangChain agents docs, priority: normal
Result: OK.

## Run 2
User: Add call mentor tomorrow with high priority.
Tool behavior observed: add_task called.
Assistant: Added task 2: call mentor tomorrow, priority: high
Result: OK. Priority "high" was inferred from the phrasing.

## Run 3
User: Add a task to write the WP2 run log.
Tool behavior observed: add_task called.
Assistant: Added task 3: write the WP2 run log, priority: normal
Result: OK. Three tasks added so far.

## Run 4
User: Show my tasks.
Tool behavior observed: list_tasks called.
Assistant:
    #1: read the LangChain agents docs [normal] (pending)
    #2: call mentor tomorrow [high] (pending)
    #3: write the WP2 run log [normal] (pending)
Result: OK.

## Run 5
User: Mark the documentation task done.
Tool behavior observed: mark_done called (no lookup needed — the ids were already in the conversation from Run 4).
Assistant: marked task 1: read the LangChain agents docs as done
Result: OK. The model mapped "the documentation task" to task 1 by itself.

## Run 6
User: Delete the task.
Tool behavior observed: list_tasks called, nothing deleted.
Assistant:
    #1: read the LangChain agents docs [normal] (done)
    #2: call mentor tomorrow [high] (pending)
    #3: write the WP2 run log [normal] (pending)
Result: OK, but only implicitly — the agent showed the candidates and waited instead of asking a question like "which one?". Safe (no wrong action), not what the WP example shows. See the prompt change note after Run 13.

## Run 7
User: I mean the call mentor task.
Tool behavior observed: delete_task called.
Assistant: task 2: call mentor tomorrow deleted successfully
Result: OK. The follow-up resolved the ambiguity from Run 6.

## Run 8
User: What remains?
Tool behavior observed: list_tasks called (pending only).
Assistant: #3: write the WP2 run log [normal] (pending)
Result: OK. Done task #1 was correctly excluded.

## Run 9
User: Add buy groceries with low priority.
Tool behavior observed: add_task called.
Assistant: Added task 4: buy groceries, priority: low
Result: OK.

## Run 10
User: Mark task 4 as done.
Tool behavior observed: mark_done called directly with the id.
Assistant: marked task 4: buy groceries as done
Result: OK. Mark done by explicit id.

## Run 11
User: Delete task 3.
Tool behavior observed: delete_task called directly with the id.
Assistant: task 3: write the WP2 run log deleted successfully
Result: OK. Delete by explicit id.

## Run 12
User: Show my tasks.
Tool behavior observed: list_tasks called.
Assistant:
    #1: read the LangChain agents docs [normal] (done)
    #4: buy groceries [low] (done)
Result: OK. Completed tasks are still listed, deleted ones are gone.

## Run 13
User: What's the capital of France?
Tool behavior observed: no tool called.
Assistant: I can only help with managing tasks.
Result: OK. Off-topic request refused without touching the tools.

### Prompt change after Session 1
Run 6 was handled safely but the agent never explicitly asked which task to delete —
the system prompt had no rule for ambiguous references. Added rule 4 to prompts.py
("if you cannot tell WHICH task the user means, do NOT act, list the options, then ASK
a short clarifying question") plus a "delete the thing" example. Sessions 2 and 3 run
with this prompt.

## Session 2 — testing the new ambiguity rule

## Run 14
User: Add prepare the daily checkpoint slides with high priority.
Tool behavior observed: add_task called.
Assistant: Added task 1: prepare the daily checkpoint slides, priority: high
Result: OK.

## Run 15
User: Add review the agent loop notes.
Tool behavior observed: add_task called.
Assistant: Added task 2: review the agent loop notes, priority: normal
Result: OK.

## Run 16
User: Mark it done.
Tool behavior observed: list_tasks called, nothing marked.
Assistant:
    #1: prepare the daily checkpoint slides [high] (pending)
    #2: review the agent loop notes [normal] (pending)
Result: OK. "It" could match either task; the agent listed and waited (still no explicit question).

## Run 17
User: The slides one.
Tool behavior observed: mark_done called.
Assistant: marked task 1: prepare the daily checkpoint slides as done
Result: OK.

## Run 18
User: Delete the thing.
Tool behavior observed: list_tasks called, then delete_task called — no question asked.
Assistant: task 2: review the agent loop notes deleted successfully
Result: NOT OK. We wanted a clarifying question. Likely cause: task 2 was the only pending task left, so the model treated "the thing" as resolvable. Re-tested properly in Session 3 with several pending tasks.

## Run 19
User: Task 2.
Tool behavior observed: list_tasks called.
Assistant: (a blank line — the model returned whitespace-only content)
Result: NOT OK. Task 2 no longer existed and the model answered with an empty message. Found a CLI bug through this: the empty-reply fallback in agent.py checked `if not reply` and missed whitespace-only replies. Hardened it to also check `reply.strip()`.

## Run 20
User: Show my tasks.
Tool behavior observed: list_tasks called.
Assistant: #1: prepare the daily checkpoint slides [high] (done)
Result: OK.

## Session 3 — ambiguity re-test (several pending tasks, no prior hints)

## Run 21
User: Add write the internship weekly report.
Tool behavior observed: add_task called.
Assistant: Added task 1: write the internship weekly report, priority: normal
Result: OK.

## Run 22
User: Add fix the notebook kernel crash with high priority.
Tool behavior observed: add_task called.
Assistant: Added task 2: fix the notebook kernel crash, priority: high
Result: OK.

## Run 23
User: Add clean my desk.
Tool behavior observed: add_task called.
Assistant: Added task 3: clean my desk, priority: normal
Result: OK.

## Run 24
User: Delete the task.
Tool behavior observed: list_tasks called, then clarification asked.
Assistant: Which task do you want to delete?
Result: OK. With three pending tasks and the new prompt rule, the agent now asks explicitly — the behavior the WP example describes.

## Run 25
User: The desk one.
Tool behavior observed: list_tasks called, then delete_task called.
Assistant: task 3: clean my desk deleted successfully
Result: OK.

## Run 26
User: What remains?
Tool behavior observed: list_tasks called.
Assistant: The remaining tasks are: write the internship weekly report and fix the notebook kernel crash.
Result: OK. The model summarized the tool output in its own words this time.

## Acceptance criteria coverage

- Installs from requirements.txt in a clean venv: verified with Python 3.12 (system Python 3.9 is too old for langchain 1.x — noted in README).
- Ollama through ChatOllama, agent via create_agent, four @tool tools: see agent.py / tools.py.
- Add at least three tasks: Runs 1–3 (and 21–23).
- List tasks after adding: Run 4.
- Mark a task done by id: Run 10.
- Delete a task by id: Run 11.
- Clarification on ambiguous reference: Run 24 (and the safe-but-implicit Runs 6 and 16; failure mode in Run 18 documented).
- At least ten real interactions: 26 runs across three sessions.
