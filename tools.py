from langchain_core.tools import tool
from state import STATE, Task, VALID_PRIORITIES

@tool
def add_task(title: str, priority: str = "normal") -> str:
    """Add a new todo task with a title and optional priority (low, normal, high) set to normal as default. Return a confirmation message."""
    priority = priority.strip().lower()
    if priority not in VALID_PRIORITIES:
        return (
            f"Invalid priority '{priority}'. "
            f"Valid priorities are: {', '.join(VALID_PRIORITIES)}. "
            "Task was not added."
        )
    task = Task(id=STATE.next_id, title=title, priority=priority)
    STATE.tasks.append(task)
    STATE.next_id += 1
    return f"Added task {task.id}: {task.title}, priority: {task.priority}"
   
@tool
def list_tasks (include_done: bool = True) -> str:
    """List the todo tasks. By default (include_done=True) show EVERY task, both pending and done. Pass include_done=False ONLY when the user explicitly asks for pending/remaining/unfinished tasks. Return a well formatted string of tasks."""
    if not STATE.tasks:
        return "You have no tasks to do for now"
    else:
        tasks_str = []
        for task in STATE.tasks: 
            if not include_done and task.done:
                continue
            else:
                status = "done" if task.done else "pending"
            tasks_str.append(f"#{task.id}: {task.title} [{task.priority}] ({status})")
        return "\n".join(tasks_str)
    
@tool
def mark_done(task_id: int) -> str:
    """mark a task as done and return a confirmation message."""
    for task in STATE.tasks:
        if task.id==task_id:
            task.done= True
            return f"marked task {task.id}: {task.title} as done"
    return f"no task found with this id: {task_id}"

@tool
def delete_task(task_id: int) -> str:
    """Delete task when given its id and return a confirmation message"""
    for task in STATE.tasks:
        if task_id== task.id:
            STATE.tasks.remove(task)
            return f"task {task.id}: {task.title} deleted successfully"
    return f"No task found with id {task_id}."

@tool
def change_priority(task_id: int, priority: str) -> str:
    """Change the priority of a task when given its id and return a confirmation message"""
    priority = priority.strip().lower()
    if priority not in VALID_PRIORITIES:
        return (
            f"Invalid priority '{priority}'. "
            f"Valid priorities are: {', '.join(VALID_PRIORITIES)}. "
            "Priority was not changed."
        )
    for task in STATE.tasks:
        if task.id == task_id:
            old_priority = task.priority
            task.priority = priority
            return f"Changed priority of task {task.id}: {task.title} from {old_priority} to {task.priority}"
    return f"No task found with id {task_id}."