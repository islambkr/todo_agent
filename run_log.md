((.venv) ) user@MacBook-Air-de-user ollama_todo_agent % python agent.py
Todo agent. Type 'exit' to quit
chat> add a task called: watch the match today
  [tool called: ['add_task']]
Added task 1: watch the match today, priority: normal
chat> add another task: cook dinner 
  [tool called: ['add_task']]
Added task 2: cook dinner, priority: normal
chat> add: design the imc tshirt with a high priority
  [tool called: ['add_task']]
Added task 3: design the imc tshirt, priority: high
chat> add: edit the pictures 
  [tool called: ['add_task']]
Added task 4: edit the pictures, priority: normal
chat> add: post today
  [tool called: ['add_task']]
Added task 5: post today, priority: normal
chat> list all my tasks
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#2: cook dinner [normal] (pending)
#3: design the imc tshirt [high] (pending)
#4: edit the pictures [normal] (pending)
#5: post today [normal] (pending)
chat> delete the task: edit the pictures
  [tool called: ['list_tasks']]
  [tool called: ['delete_task']]
task 4: edit the pictures deleted successfully
chat> list the tasks
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#2: cook dinner [normal] (pending)
#3: design the imc tshirt [high] (pending)
#5: post today [normal] (pending)
chat> mark the cook dinner as done
  [tool called: ['list_tasks']]
  [tool called: ['mark_done']]
marked task 2: cook dinner as done
chat> list just the pending tasks
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#3: design the imc tshirt [high] (pending)
#5: post today [normal] (pending)
chat> list all tasks
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#3: design the imc tshirt [high] (pending)
#5: post today [normal] (pending)
chat> show me the tasks i have marked as done
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#2: cook dinner [normal] (done)
#3: design the imc tshirt [high] (pending)
#5: post today [normal] (pending)
chat> delete the task
Please specify which task you would like me to delete.
chat> the task number 5   
  [tool called: ['delete_task']]
task 5: post today deleted successfully
chat> list all the tasks 
  [tool called: ['list_tasks']]
#1: watch the match today [normal] (pending)
#3: design the imc tshirt [high] (pending)
chat> 