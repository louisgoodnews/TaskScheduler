# TaskScheduler

[![License](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A robust, asynchronous task scheduling library for Python that allows you to schedule and manage tasks with precision and ease.

## Features

- 🕒 Schedule one-time or recurring tasks with millisecond precision
- ⚡ Asynchronous task execution using asyncio
- 🏗️ Builder pattern for easy task creation
- 🔍 Task management (add, remove, list, search)
- 📊 Task result collection and retrieval
- 🛡️ Thread-safe operations
- 🎯 Support for task prioritization
- ⏱️ Configurable task intervals and execution times

## Installation

```bash
pip install git+https://github.com/louisgoodnews/TaskScheduler.git
cd TaskScheduler
pip install -r requirements.txt
```

## Quick Start

```python
import asyncio
from datetime import datetime, timedelta
from taskscheduler import TaskScheduler

# Create a task scheduler instance
scheduler = TaskScheduler()

# Define a simple task
async def my_task(name: str):
    print(f"Hello, {name}! The time is {datetime.now()}")
    return f"Task completed for {name}"

# Schedule a one-time task
scheduler.schedule(
    function=my_task,
    starting_time=datetime.now() + timedelta(seconds=5),  # Run after 5 seconds
    args=("World",),
    identifier="greeting_task"
)

# Schedule a recurring task
scheduler.schedule(
    function=my_task,
    starting_time=datetime.now() + timedelta(seconds=10),  # Start in 10 seconds
    interval=30,  # Run every 30 seconds
    args=("Recurring Task",),
    ending_time=datetime.now() + timedelta(minutes=5)  # Stop after 5 minutes
)

# Start the scheduler
scheduler.start()

# Keep the script running
asyncio.get_event_loop().run_forever()
```

## Advanced Usage

### Using the Builder Pattern

```python
from taskscheduler import ScheduledTaskBuilder

# Create a task using the builder pattern
task = (
    ScheduledTaskBuilder()
    .with_function(my_task)
    .with_starting_time(datetime.now() + timedelta(minutes=1))
    .with_args("Builder Pattern")
    .with_interval(60)  # Run every minute
    .with_identifier("builder_task")
    .build()
)

scheduler.schedule_task(task)
```

### Task Results

```python
# Schedule a task that returns a value
task_id = scheduler.schedule(
    function=lambda: "Task completed at " + str(datetime.now()),
    starting_time=datetime.now()
)

# Later, get the result
result = scheduler.get_result(task_id)
print(f"Task result: {result}")
```

## API Reference

### TaskScheduler

The main scheduler class that manages task execution.

#### Methods

- `schedule(function, starting_time, interval=0, ending_time=None, *args, **kwargs) -> str`: Schedule a new task
- `unschedule(identifier: str) -> bool`: Remove a scheduled task
- `start()`: Start the scheduler
- `stop()`: Stop the scheduler
- `get_result(identifier: str) -> Any`: Get the result of a completed task
- `get_loop() -> asyncio.AbstractEventLoop`: Get the event loop used by the scheduler

### ScheduledTaskBuilder

A builder class for creating scheduled tasks with a fluent interface.

#### Methods

- `with_function(function: Callable[..., Any]) -> Self`: Set the task function
- `with_starting_time(when: datetime) -> Self`: Set when the task should first run
- `with_interval(seconds: int) -> Self`: Set the interval for recurring tasks
- `with_ending_time(when: datetime) -> Self`: Set when a recurring task should stop
- `with_args(*args) -> Self`: Set positional arguments for the task
- `with_kwargs(**kwargs) -> Self`: Set keyword arguments for the task
- `with_identifier(identifier: str) -> Self`: Set a custom identifier for the task
- `build() -> ScheduledTask`: Create the scheduled task

## Error Handling

The scheduler provides comprehensive error handling and logging. All scheduled tasks are executed within a try-except block to prevent one failing task from affecting others.

## Contributing

Contributions are welcome! Please read our [Contributing Guidelines](CONTRIBUTING.md) for details on how to submit pull requests, report issues, or suggest enhancements.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with ❤️ using Python's asyncio
- Inspired by various task scheduling libraries and patterns
