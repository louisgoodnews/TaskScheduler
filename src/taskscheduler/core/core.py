"""
Author: Louis Goodnews
Date: 2025-09-16
"""

import asyncio
import heapq
import threading
import uuid

from collections.abc import ItemsView, KeysView, ValuesView
from datetime import datetime, timedelta
from typing import Any, Callable, Final, Iterator, Optional, Self

from logger import Logger


__all__: Final[list[str]] = [
    "ScheduledTask",
    "TaskScheduler",
]


class ScheduledTask:
    """
    A class representing a scheduled task in the TaskScheduler project.
    """

    def __init__(
        self,
        function: Callable[..., Any],
        starting_time: datetime,
        args: Optional[tuple[Any, ...]] = None,
        kwargs: Optional[dict[str, Any]] = None,
        ending_time: Optional[datetime] = None,
        identifier: Optional[str] = None,
        interval: int = 60,
    ) -> None:
        """
        Initialize the ScheduledTask object.

        Args:
            function (Callable[..., Any]): The function to be executed.
            starting_time (datetime): The starting time of the task.
            args (Optional[tuple[Any, ...]], optional): The arguments to be passed to the function. Defaults to None.
            kwargs (Optional[dict[str, Any]], optional): The keyword arguments to be passed to the function. Defaults to None.
            ending_time (Optional[datetime], optional): The ending time of the task. Defaults to None.
            identifier (Optional[str], optional): The identifier of the task. Defaults to None.
            interval (int, optional): The interval of the task. Defaults to 60 seconds.

        Returns:
            None
        """

        # Store the passed arguments in an instance variable
        self._args: Final[tuple[Any, ...]] = args or ()

        # Store the passed ending time in an instance variable
        self._ending_time: Final[Optional[datetime]] = ending_time

        # Store the passed callable object in an instance variable
        self._function: Final[Callable[..., Any]] = function

        # Store the passed identifier in an instance variable
        self._identifier: Final[Optional[str]] = identifier

        # Store the passed interval in an instance variable
        self._interval: Final[timedelta] = timedelta(seconds=interval)

        # Store the passed keyword arguments in an instance variable
        self._kwargs: Final[dict[str, Any]] = kwargs or {}

        # Initialize this instance's Logger object
        self._logger: Logger = Logger.get_logger(name=self.__class__.__name__)

        # Store the next execution time in an instance variable
        self._next_execution_time: datetime = starting_time

        # Store the passed persistent flag in an instance variable
        self._persistent: Final[bool] = interval > 0

        # Initialize this instance's Queue object
        self._queue: Final[asyncio.Queue] = asyncio.Queue()

        # Store the passed starting time in an instance variable
        self._starting_time: Final[datetime] = starting_time

    def __contains__(
        self,
        key: str,
    ) -> bool:
        """
        Check if the ScheduledTask object contains a specified key.

        Args:
            key (str): The key to check.

        Returns:
            bool: True if the ScheduledTask object contains the specified key, False otherwise.
        """

        return key in self.__dict__

    def __eq__(
        self,
        other: "ScheduledTask",
    ) -> bool:
        """
        Check if this ScheduledTask object is equal to another ScheduledTask object.

        This method compares the identifiers of this ScheduledTask object with the identifier of the other ScheduledTask object.
        It returns True if the identifiers of this ScheduledTask object and the other ScheduledTask object are equal otherwise it returns False.

        Args:
            other (ScheduledTask): The other ScheduledTask object.

        Returns:
            bool: True if this ScheduledTask object is equal to the other ScheduledTask object, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTask
        if not isinstance(
            other,
            ScheduledTask,
        ):
            # Return False if the passed object is not an instance of ScheduledTask
            return False

        # Return True if the identifiers of this ScheduledTask object and the other ScheduledTask object are equal otherwise return False
        return self.identifier == other.identifier

    def __getitem__(
        self,
        key: str,
    ) -> Any:
        """
        Get the value of a configuration key.

        Args:
            key (str): The key of the configuration value.

        Returns:
            Any: The value of the configuration key.

        Raises:
            KeyError: If the specified key is not found.
        """

        return self.__dict__[key]

    def __gt__(
        self,
        other: "ScheduledTask",
    ) -> bool:
        """
        Check if this ScheduledTask object is greater than another ScheduledTask object.

        This method compares the next execution time of this ScheduledTask object with the next execution time of the other ScheduledTask object.
        It returns True if the next execution time of this ScheduledTask object is greater than the next execution time of the other ScheduledTask object otherwise it returns False.

        Args:
            other (ScheduledTask): The other ScheduledTask object.

        Returns:
            bool: True if this ScheduledTask object is greater than the other ScheduledTask object, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTask
        if not isinstance(
            other,
            ScheduledTask,
        ):
            # Return False if the passed object is not an instance of ScheduledTask
            return False

        # Return True if the next execution time of this ScheduledTask object is greater than the next execution time of the other ScheduledTask object otherwise return False
        return self.next_execution_time > other.next_execution_time

    def __lt__(
        self,
        other: "ScheduledTask",
    ) -> bool:
        """
        Check if this ScheduledTask object is less than another ScheduledTask object.

        This method compares the next execution time of this ScheduledTask object with the next execution time of the other ScheduledTask object.
        It returns True if the next execution time of this ScheduledTask object is less than the next execution time of the other ScheduledTask object otherwise it returns False.

        Args:
            other (ScheduledTask): The other ScheduledTask object.

        Returns:
            bool: True if this ScheduledTask object is less than the other ScheduledTask object, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTask
        if not isinstance(
            other,
            ScheduledTask,
        ):
            # Return False if the passed object is not an instance of ScheduledTask
            return False

        # Return True if the next execution time of this ScheduledTask object is less than the next execution time of the other ScheduledTask object otherwise return False
        return self.next_execution_time < other.next_execution_time

    def __repr__(self) -> str:
        """
        Get a string representation of the ScheduledTask object.

        Returns:
            str: A string representation of the ScheduledTask object.
        """

        return f"<{self.__class__.__name__}(args={self._args}, ending_time={self._ending_time}, function={self._function}, future={self._future}, identifier={self._identifier}, interval={self._interval}, kwargs={self._kwargs}, next_execution_time={self._next_execution_time}, persistent={self._persistent}, starting_time={self._starting_time})>"

    def __setitem__(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Set the value of a configuration key.

        Args:
            key (str): The key of the configuration value.
            value (Any): The value of the configuration key.

        Returns:
            None

        Raises:
            AttributeError: If the key is not a valid attribute of the ScheduledTask object.
        """

        # Check if the key is not "_next_ending_time"
        if key != "_next_ending_time":
            # Raise an AttributeError if the key is not a valid attribute of the ScheduledTask object
            raise AttributeError(
                f"{key} is not intended to be a mutable attribute of {self.__class__.__name__}"
            )

        # Set the value of the configuration key
        self.__dict__[key] = value

    def __str__(self) -> str:
        """
        Get a string representation of the ScheduledTask object.

        Returns:
            str: A string representation of the ScheduledTask object.
        """

        return self.__repr__()

    @property
    def args(self) -> tuple[Any, ...]:
        """
        Get the arguments of the scheduled task.

        Returns:
            tuple[Any, ...]: The arguments of the scheduled task.
        """

        return self._args

    @property
    def ending_time(self) -> datetime:
        """
        Get the ending time of the scheduled task.

        Returns:
            datetime: The ending time of the scheduled task.
        """

        return self._ending_time

    @property
    def function(self) -> Callable[..., Any]:
        """
        Get the function of the scheduled task.

        Returns:
            Callable[..., Any]: The function of the scheduled task.
        """

        return self._function

    @property
    def identifier(self) -> Optional[str]:
        """
        Get the identifier of the scheduled task.

        Returns:
            Optional[str]: The identifier of the scheduled task.
        """

        return self._identifier

    @property
    def interval(self) -> timedelta:
        """
        Get the interval of the scheduled task.

        Returns:
            timedelta: The interval of the scheduled task.
        """

        return self._interval

    @property
    def kwargs(self) -> dict[str, Any]:
        """
        Get the keyword arguments of the scheduled task.

        Returns:
            dict[str, Any]: The keyword arguments of the scheduled task.
        """

        return self._kwargs

    @property
    def next_execution_time(self) -> datetime:
        """
        Get the next execution time of the scheduled task.

        Returns:
            datetime: The next execution time of the scheduled task.
        """

        return self._next_execution_time

    @next_execution_time.setter
    def next_execution_time(
        self,
        value: datetime,
    ) -> None:
        """
        Set the next execution time of the scheduled task.

        Args:
            value (datetime): The next execution time of the scheduled task.
        """

        # Check if the next execution time is a datetime object
        if not isinstance(
            value,
            datetime,
        ):
            # Raise a ValueError if the next execution time is not a datetime object
            raise ValueError("The next execution time must be a datetime object.")

        # Check if the next execution time is less than the starting time
        if value < self._starting_time:
            # Raise a ValueError if the next execution time is less than the starting time
            raise ValueError(
                "The next execution time must be greater than the starting time."
            )

        # Update the next execution time
        self._next_execution_time = value

    @property
    def persistent(self) -> bool:
        """
        Get the persistent flag of the scheduled task.

        Returns:
            bool: The persistent flag of the scheduled task.
        """

        return self._persistent

    @property
    def queue(self) -> asyncio.Queue:
        """
        Get the Queue object of the scheduled task.

        Returns:
            asyncio.Queue: The Queue object of the scheduled task.
        """

        return self._queue

    @property
    def starting_time(self) -> datetime:
        """
        Get the starting time of the scheduled task.

        Returns:
            datetime: The starting time of the scheduled task.
        """

        return self._starting_time

    async def get_result(self) -> Any:
        """
        Get the result of the scheduled task.

        Returns:
            Any: The result of the scheduled task.
        """

        # Get the result of the scheduled task
        (
            kind,
            value,
        ) = await self._queue.get()

        # Check if the result is a result
        if kind == "result":
            # Return the result
            return value

        # Check if the result is an exception
        elif kind == "exception":
            # Raise the exception
            raise value

    def is_persistent(self) -> bool:
        """
        Check if the scheduled task is persistent.

        Returns:
            bool: True if the scheduled task is persistent, False otherwise.
        """

        return self._persistent

    def reschedule(self) -> None:
        """
        Reschedule the scheduled task.

        This method reschedules the scheduled task if it is persistent.
        To do so, it increments the next execution time by the interval.

        Returns:
            None

        Raises:
            ValueError: If the task is not persistent.
        """

        # Check if the task is not persistent
        if not self._persistent:
            # Raise a ValueError if the task is not persistent
            raise ValueError("The task is not persistent.")

        # Reschedule the task
        self._next_execution_time += self._interval

    def run(self) -> Any:
        """
        Run the scheduled task.

        Returns:
            Any: The result of the scheduled task.
        """

        try:
            # Run the scheduled task
            result: Any = self.function(
                *self.args,
                **self.kwargs,
            )

            # Check if the queue is not full
            if not self._queue.full():
                # Set the result of the queue
                self._queue.put_nowait(item=result)
        except Exception as e:
            # Log the exception
            self._logger.exception(
                exception=e,
                message=f"An error occurred while running the scheduled task: {e}",
            )

            # Set the exception of the queue
            self._queue.put_nowait(item=e)


class ScheduledTaskCollection:
    """
    A class representing a collection of scheduled tasks.
    """

    def __init__(self) -> None:
        """
        Initialize the ScheduledTaskCollection object.

        This method is used to initialize the ScheduledTaskCollection object.

        Returns:
            None
        """

        # Initialize this instance's Logger object
        self._logger: Logger = Logger.get_logger(name=self.__class__.__name__)

        # Initialize this instance's scheduled tasks list
        self._scheduled_tasks_dict: dict[str, ScheduledTask] = {}

        # Initialize this instance's scheduled tasks list
        self._scheduled_tasks_list: list[ScheduledTask] = []

    def __getitem__(
        self,
        key: Union[int, str],
    ) -> ScheduledTask:
        """
        Get a scheduled task from the collection.

        This method gets a scheduled task from the collection.

        Args:
            key (int): The index of the scheduled task.

        Returns:
            ScheduledTask: The scheduled task.
        """

        # Check if the key is an integer
        if isinstance(
            key,
            int,
        ):
            # Return the scheduled task from the list
            return self._scheduled_tasks_list[key]

        # Return the scheduled task from the dictionary
        return self._scheduled_tasks_dict[key]

    def __gt__(
        self,
        other: "ScheduledTaskCollection",
    ) -> bool:
        """
        Compare the scheduled tasks in the collection.

        This method compares the scheduled tasks in the collection.

        Args:
            other (ScheduledTaskCollection): The other collection to compare.

        Returns:
            bool: True if this collection is greater than the other collection, False otherwise.
        """

        # Check if the other collection is not a ScheduledTaskCollection object
        if not isinstance(
            other,
            ScheduledTaskCollection,
        ):
            # Raise a TypeError if the other collection is not a ScheduledTaskCollection object
            raise TypeError(
                "The other collection must be a ScheduledTaskCollection object."
            )

        # Return True if this collection is greater than the other collection, False otherwise
        return len(self._scheduled_tasks_list) > len(other._scheduled_tasks_list)

    def __iter__(self) -> Iterator[ScheduledTask]:
        """
        Iterate over the scheduled tasks in the collection.

        This method iterates over the scheduled tasks in the collection.

        Returns:
            Iterator[ScheduledTask]: The iterator over the scheduled tasks.
        """

        # Return the iterator over the scheduled tasks
        return iter(self._scheduled_tasks_list)

    def __len__(self) -> int:
        """
        Get the number of scheduled tasks in the collection.

        Returns:
            int: The number of scheduled tasks in the collection.
        """

        # Return the number of scheduled tasks in the collection
        return len(self._scheduled_tasks_list)

    def __lt__(
        self,
        other: "ScheduledTaskCollection",
    ) -> bool:
        """
        Compare the scheduled tasks in the collection.

        This method compares the scheduled tasks in the collection.

        Args:
            other (ScheduledTaskCollection): The other collection to compare.

        Returns:
            bool: True if this collection is less than the other collection, False otherwise.
        """

        # Check if the other collection is not a ScheduledTaskCollection object
        if not isinstance(
            other,
            ScheduledTaskCollection,
        ):
            # Raise a TypeError if the other collection is not a ScheduledTaskCollection object
            raise TypeError(
                "The other collection must be a ScheduledTaskCollection object."
            )

        # Return True if this collection is less than the other collection, False otherwise
        return len(self._scheduled_tasks_list) < len(other._scheduled_tasks_list)

    def __repr__(self) -> str:
        """
        Get the string representation of the collection.

        Returns:
            str: The string representation of the collection.
        """

        # Return the string representation of the collection
        return f"<{self.__class__.__name__}(scheduled_tasks={len(self._scheduled_tasks_list)}{'entries' if len(self._scheduled_tasks_list) != 1 else 'entry'})>"

    def __str__(self) -> str:
        """
        Get the string representation of the collection.

        Returns:
            str: The string representation of the collection.
        """

        # Return the string representation of the collection
        return f"<{self.__class__.__name__}(scheduled_tasks={', '.join(map(str, self._scheduled_tasks_list))})>"

    def add(
        self,
        scheduled_task: ScheduledTask,
    ) -> None:
        """
        Add a scheduled task to the collection.

        This method adds a scheduled task to the collection.

        Args:
            scheduled_task (ScheduledTask): The scheduled task to add.

        Returns:
            None
        """

        # Add the scheduled task to the list
        heapq.heappush(self._scheduled_tasks_list, scheduled_task)

        # Add the scheduled task to the dictionary
        self._scheduled_tasks_dict[scheduled_task.identifier] = scheduled_task

    def clear(self) -> None:
        """
        Clear the collection.

        This method clears the collection.

        Returns:
            None
        """

        # Clear the list
        self._scheduled_tasks_list.clear()

        # Clear the dictionary
        self._scheduled_tasks_dict.clear()

    def get(
        self,
        identifier: str,
    ) -> Optional[ScheduledTask]:
        """
        Get a scheduled task from the collection.

        This method gets a scheduled task from the collection.

        Args:
            identifier (str): The identifier of the scheduled task to get.

        Returns:
            Optional[ScheduledTask]: The scheduled task if found, None otherwise.
        """

        # Get the scheduled task from the dictionary
        return self._scheduled_tasks_dict.get(identifier)

    def get_all(self) -> list[ScheduledTask]:
        """
        Get all scheduled tasks from the collection.

        This method gets all scheduled tasks from the collection.

        Returns:
            list[ScheduledTask]: The list of scheduled tasks.
        """

        # Return the list of scheduled tasks
        return self._scheduled_tasks_list

    def is_empty(self) -> bool:
        """
        Check if the collection is empty.

        This method checks if the collection is empty.

        Returns:
            bool: True if the collection is empty, False otherwise.
        """

        # Return True if the collection is empty, False otherwise
        return len(self._scheduled_tasks_list) == 0

    def next(self) -> Optional[ScheduledTask]:
        """
        Get the next scheduled task from the collection.

        This method gets the next scheduled task from the collection.

        Returns:
            Optional[ScheduledTask]: The next scheduled task if found, None otherwise.
        """

        # Check if the collection is not empty and the next execution time is less than or equal to the current time
        if (
            self._scheduled_tasks_list
            and self._scheduled_tasks_list[0].next_execution_time <= datetime.now()
        ):
            # Return the next scheduled task
            scheduled_task: ScheduledTask = heapq.heappop(self._scheduled_tasks_list)

            # Remove the scheduled task from the dictionary
            del self._scheduled_tasks_dict[scheduled_task.identifier]

            # Return the next scheduled task
            return scheduled_task

        # Return None if the collection is empty or the next execution time is greater than the current time
        return None

    def remove(
        self,
        scheduled_task: Union[int, ScheduledTask, str],
    ) -> None:
        """
        Remove a scheduled task from the collection.

        This method removes a scheduled task from the collection.

        Args:
            scheduled_task (Union[int, ScheduledTask, str]): The scheduled task to remove.

        Returns:
            None
        """

        # Check if the scheduled task is a string
        if isinstance(
            scheduled_task,
            str,
        ):
            # Remove the scheduled task from the dictionary
            scheduled_task = self._scheduled_tasks_dict.pop(scheduled_task)

            # Remove the scheduled task from the list
            self._scheduled_tasks_list.remove(scheduled_task)

            # Re-heapify the scheduled tasks list
            heapq.heapify(self._scheduled_tasks_list)

            # Return early
            return

        # Check if the scheduled task is an integer or a ScheduledTask object
        if isinstance(
            scheduled_task,
            (int, ScheduledTask),
        ):
            # Remove the scheduled task from the list
            scheduled_task = self._scheduled_tasks_list.pop(scheduled_task)

            # Remove the scheduled task from the dictionary
            del self._scheduled_tasks_dict[scheduled_task.identifier]

            # Re-heapify the scheduled tasks list
            heapq.heapify(self._scheduled_tasks_list)

            # Return early
            return

    def size(self) -> int:
        """
        Get the size of the collection.

        This method gets the size of the collection.

        Returns:
            int: The size of the collection.
        """

        # Return the size of the collection
        return len(self._scheduled_tasks_list)

    def sort(self) -> None:
        """
        Sort the collection.

        This method sorts the collection by the next execution time of the scheduled tasks.

        Returns:
            None
        """

        # Sort the collection
        self._scheduled_tasks_list.sort(key=lambda x: x.next_execution_time)


class ScheduledTaskFactory:
    """
    A class representing a factory for creating scheduled tasks.
    """

    @classmethod
    def create(
        cls,
        function: Callable[..., Any],
        starting_time: datetime,
        args: Optional[tuple[Any, ...]] = None,
        kwargs: Optional[dict[str, Any]] = None,
        ending_time: Optional[datetime] = None,
        identifier: Optional[str] = None,
        interval: Optional[int] = None,
    ) -> ScheduledTask:
        """
        Create and return a new ScheduledTask instance.

        This method is used to create and return a new ScheduledTask instance.

        Args:
            function (Callable[..., Any]): The function to be executed.
            starting_time (datetime): The starting time of the task.
            args (Optional[tuple[Any, ...]], optional): The arguments to be passed to the function. Defaults to None.
            kwargs (Optional[dict[str, Any]], optional): The keyword arguments to be passed to the function. Defaults to None.
            ending_time (Optional[datetime], optional): The ending time of the task. Defaults to None.
            identifier (Optional[str], optional): The identifier of the task. Defaults to None.
            interval (Optional[int], optional): The interval of the task. Defaults to None.

        Returns:
            ScheduledTask: The created ScheduledTask instance.
        """

        return ScheduledTask(
            args=args,
            function=function,
            ending_time=ending_time,
            identifier=identifier,
            interval=interval,
            kwargs=kwargs,
            starting_time=starting_time,
        )


class ScheduledTaskBuilder:
    """
    A class representing a builder for creating scheduled tasks.
    """

    def __init__(self) -> None:
        """
        Initialize the ScheduledTaskBuilder object.

        This method is used to initialize the ScheduledTaskBuilder object.

        Returns:
            None
        """

        # Initialize the configuration dictionary
        self._configuration: dict[str, Any] = {}

    def __contains__(
        self,
        key: str,
    ) -> bool:
        """
        Check if a configuration value exists.

        Args:
            key (str): The key of the configuration value.

        Returns:
            bool: True if the configuration value exists, False otherwise.
        """

        return key in self._configuration

    def __delitem__(
        self,
        key: str,
    ) -> None:
        """
        Delete a configuration value.

        Args:
            key (str): The key of the configuration value.
        """

        del self._configuration[key]

    def __eq__(
        self,
        other: "ScheduledTaskBuilder",
    ) -> bool:
        """
        Check if two ScheduledTaskBuilder objects are equal.

        Args:
            other (ScheduledTaskBuilder): The other ScheduledTaskBuilder object.

        Returns:
            bool: True if the two ScheduledTaskBuilder objects are equal, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTaskBuilder
        if not isinstance(
            other,
            ScheduledTaskBuilder,
        ):
            # Return False if the passed object is not an instance of ScheduledTaskBuilder
            return False

        # Return True if the configurations are equal otherwise return False
        return self._configuration == other._configuration

    def __getitem__(
        self,
        key: str,
    ) -> Any:
        """
        Get a configuration value.

        Args:
            key (str): The key of the configuration value.

        Returns:
            Any: The configuration value.
        """

        return self._configuration[key]

    def __gt__(
        self,
        other: "ScheduledTaskBuilder",
    ) -> bool:
        """
        Check if this ScheduledTaskBuilder object is greater than another ScheduledTaskBuilder object.

        Args:
            other (ScheduledTaskBuilder): The other ScheduledTaskBuilder object.

        Returns:
            bool: True if this ScheduledTaskBuilder object is greater than the other ScheduledTaskBuilder object, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTaskBuilder
        if not isinstance(
            other,
            ScheduledTaskBuilder,
        ):
            # Return False if the passed object is not an instance of ScheduledTaskBuilder
            return False

        # Return True if the configurations are greater than the other configurations otherwise return False
        return self._configuration > other._configuration

    def __iter__(
        self,
    ) -> Iterator[str]:
        """
        Iterate over the configuration values.

        Returns:
            Iterator[str]: An iterator over the configuration values.
        """

        return iter(self._configuration)

    def __len__(self) -> int:
        """
        Get the number of configuration values.

        Returns:
            int: The number of configuration values.
        """

        return len(self._configuration)

    def __lt__(
        self,
        other: "ScheduledTaskBuilder",
    ) -> bool:
        """
        Check if this ScheduledTaskBuilder object is less than another ScheduledTaskBuilder object.

        Args:
            other (ScheduledTaskBuilder): The other ScheduledTaskBuilder object.

        Returns:
            bool: True if this ScheduledTaskBuilder object is less than the other ScheduledTaskBuilder object, False otherwise.
        """

        # Check if the passed object is an instance of ScheduledTaskBuilder
        if not isinstance(
            other,
            ScheduledTaskBuilder,
        ):
            # Return False if the passed object is not an instance of ScheduledTaskBuilder
            return False

        # Return True if the configurations are less than the other configurations otherwise return False
        return self._configuration < other._configuration

    def __repr__(self) -> str:
        """
        Get a string representation of the ScheduledTaskBuilder object.

        Returns:
            str: A string representation of the ScheduledTaskBuilder object.
        """

        return f"<{self.__class__.__name__}(configuration={self._configuration})>"

    def __setitem__(
        self,
        key: str,
        value: Any,
    ) -> None:
        """
        Set a configuration value.

        Args:
            key (str): The key of the configuration value.
            value (Any): The value of the configuration value.
        """

        self._configuration[key] = value

    def __str__(self) -> str:
        """
        Get a string representation of the ScheduledTaskBuilder object.

        Returns:
            str: A string representation of the ScheduledTaskBuilder object.
        """

        return self.__repr__()

    @property
    def configuration(self) -> dict[str, Any]:
        """
        Get a copy of the configuration dictionary.

        Returns:
            dict[str, Any]: A copy of the configuration dictionary.
        """

        return self._configuration.copy()

    def build(self) -> ScheduledTask:
        """
        Build and return a new ScheduledTask instance.

        This method is used to build and return a new ScheduledTask instance.

        Returns:
            ScheduledTask: The built ScheduledTask instance.
        """

        return ScheduledTaskFactory.create(**self._configuration)

    def items(self) -> ItemsView[str, Any]:
        """
        Get a view of the configuration dictionary.

        Returns:
            ItemsView[str, Any]: A view of the configuration dictionary.
        """

        return self._configuration.items()

    def keys(self) -> KeysView[str]:
        """
        Get a view of the configuration dictionary keys.

        Returns:
            KeysView[str]: A view of the configuration dictionary keys.
        """

        return self._configuration.keys()

    def values(self) -> ValuesView[Any]:
        """
        Get a view of the configuration dictionary values.

        Returns:
            ValuesView[Any]: A view of the configuration dictionary values.
        """

        return self._configuration.values()

    def with_args(
        self,
        *args,
    ) -> Self:
        """
        Set the args in the configuration dictionary.

        Args:
            *args (tuple[Any]): The args to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Check if the 'args' key exists in the configuration dictionary
        if "args" not in self._configuration:
            # Initialize the 'args' key in the configuration dictionary
            self._configuration["args"] = ()

        # Update the args in the configuration dictionary
        self._configuration["args"] += args

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_ending_time(
        self,
        value: datetime,
    ) -> Self:
        """
        Set the ending time in the configuration dictionary.

        Args:
            value (datetime): The ending time to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Set the ending time in the configuration dictionary
        self._configuration["ending_time"] = value

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_function(
        self,
        value: Callable[..., Any],
    ) -> Self:
        """
        Set the function in the configuration dictionary.

        Args:
            value (Callable[..., Any]): The function to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Set the function in the configuration dictionary
        self._configuration["function"] = value

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_identifier(
        self,
        value: Optional[str] = None,
    ) -> Self:
        """
        Set the identifier in the configuration dictionary.

        This method will pass the passed value to the configuration dictionary.
        Should the passed value be None (as this function is meant to be used),
        the identifier will be a random generated universal unique identifier (UUID).

        Args:
            value (Optional[str]): The identifier to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Check if the passed value is None
        if value is None:
            # Update the passed value with a random generated universal unique identifier
            value = uuid.uuid4().hex

        # Set the identifier in the configuration dictionary
        self._configuration["identifier"] = value

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_interval(
        self,
        value: int = 60,
    ) -> Self:
        """
        Set the interval in the configuration dictionary.

        Args:
            value (int): The interval to be set in seconds. Defaults to 60 seconds.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Set the interval in the configuration dictionary
        self._configuration["interval"] = value

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_kwargs(
        self,
        **kwargs,
    ) -> Self:
        """
        Set the kwargs in the configuration dictionary.

        Args:
            **kwargs (dict[str, Any]): The kwargs to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Chck if the 'kwargs' key exists in the configuration dictionary
        if "kwargs" not in self._configuration:
            # Initialize the 'kwargs' key in the configuration dictionary
            self._configuration["kwargs"] = {}

        # Update the kwargs in the configuration dictionary
        self._configuration["kwargs"].update(kwargs)

        # Return the ScheduledTaskBuilder object to the caller
        return self

    def with_starting_time(
        self,
        value: datetime,
    ) -> Self:
        """
        Set the starting time in the configuration dictionary.

        Args:
            value (datetime): The starting time to be set.

        Returns:
            Self: The ScheduledTaskBuilder object.
        """

        # Set the starting time in the configuration dictionary
        self._configuration["starting_time"] = value

        # Return the ScheduledTaskBuilder object to the caller
        return self


class TaskScheduler:
    """
    A class representing the task scheduler in the TaskScheduler project.
    """

    # Initialize the shared instance for singleton pattern
    _shared_instance: Optional["TaskScheduler"] = None

    def __new__(cls) -> "TaskScheduler":
        """
        Initialize the shared instance for singleton pattern.

        This method is used to create a new instance of the TaskScheduler class.
        Once the instance is created, it is stored in the _shared_instance attribute.
        If the instance already exists, it is returned.

        Returns:
            TaskScheduler: The shared instance of the TaskScheduler class.
        """

        # Check if the shared instance is None
        if not cls._shared_instance:
            # Create a new instance of the TaskScheduler class
            cls._shared_instance = super(TaskScheduler, cls).__new__(cls)

            # Initialize the task scheduler
            cls._shared_instance.init()

        # Return the shared instance
        return cls._shared_instance

    def init(self) -> None:
        """
        Initialize the task scheduler.

        This method is used to initialize the task scheduler.
        """

        # Initialize this instance's collection
        self._collection: Final[ScheduledTaskCollection] = ScheduledTaskCollection()

        # Initialize this instance's Logger object
        self._logger: Final[Logger] = Logger.get_logger(name=self.__class__.__name__)

        # Initialize this instance's event loop
        self._loop: Optional[asyncio.AbstractEventLoop] = None

        # Initialize this instance's queue
        self._queue: Final[asyncio.Queue] = asyncio.Queue()

        # Initialize this instance's results
        self._results: Final[dict[str, list[Any]]] = {}

        # Initialize this instance's running flag to False
        self._running: bool = False

        # Initialize this instance's thread
        self._thread: Optional[threading.Thread] = None

    @property
    def results(self) -> dict[str, list[Any]]:
        """
        Get the results.

        This property is used to get the results.

        Returns:
            dict[str, list[Any]]: The results.
        """

        # Return the results
        return self._results

    def get_loop(self) -> asyncio.AbstractEventLoop:
        """
        Get the event loop.

        This method is used to get the event loop.

        Returns:
            asyncio.AbstractEventLoop: The event loop.
        """

        # Check if a loop is already running
        if self._loop and self._loop.is_running():
            # Return the event loop
            return self._loop

        try:
            # Return the event loop
            return asyncio.get_running_loop()
        except RuntimeError:
            # Return the event loop
            return asyncio.new_event_loop()

    def get_result(
        self,
        identifier: str,
    ) -> Optional[Any]:
        """
        Get the result.

        This method is used to get the result.

        Args:
            identifier (str): The identifier of the scheduled task.

        Returns:
            Optional[Any]: The result.
        """

        # Get the results
        results: list[Any] = self._results.get(identifier)

        # Check if the results are None
        if not results:
            # Return None
            return None

        # Return the result
        return results.pop(0)

    async def run(self) -> None:
        """
        Run the task scheduler.

        This method is used to run the task scheduler.

        Returns:
            None
        """

        while self._running:
            # Get the next scheduled task
            scheduled_task: Optional[ScheduledTask] = self._collection.next()

            # Check if the scheduled task is None
            if not scheduled_task:
                # Wait for 1 second
                await asyncio.sleep(1)

                # Go to the next iteration
                continue

            # Get the current timestamp
            now: datetime = datetime.now()

            # Calculate the time to wait
            time_to_wait: float = (
                scheduled_task.next_execution_time - now
            ).total_seconds()

            # Check if the time to wait is less than or equal to 0
            if time_to_wait > 0:
                # Wait for the time to wait
                await asyncio.sleep(delay=time_to_wait)

            # Run the scheduled task
            asyncio.create_task(coro=asyncio.to_thread(scheduled_task.run))

            # Check if the identifier is not in the results
            if scheduled_task.identifier not in self._results:
                # Initialize the list
                self._results[scheduled_task.identifier] = []

            try:
                # Attempt to await the result
                self._results[scheduled_task.identifier].append(
                    await scheduled_task.get_result()
                )
            except Exception as e:
                # Log the exception
                self._logger.exception(
                    exception=e,
                    message=f"Failed to store result for scheduled task {scheduled_task.identifier}",
                )

            # Check if the scheduled task is persistent
            if scheduled_task.is_persistent():
                # Reschedule the scheduled task
                scheduled_task.reschedule()

                # Add the scheduled task to the collection
                self._collection.add(scheduled_task=scheduled_task)
            else:
                # Remove the scheduled task from the collection
                self._collection.remove(scheduled_task=scheduled_task)

    def schedule(
        self,
        function: Callable[..., Any],
        interval: int = 0,
        ending_time: Optional[datetime] = None,
        starting_time: Optional[datetime] = None,
        *args,
        **kwargs,
    ) -> str:
        """
        Schedule a task.

        This method is used to schedule a task.

        Args:
            function (Callable[..., Any]): The function to be executed.
            interval (int): The interval of the task in seconds. Defaults to 0.
            ending_time (Optional[datetime]): The ending time of the task. Defaults to None.
            starting_time (Optional[datetime]): The starting time of the task. Defaults to None.
            *args (tuple[Any]): The arguments to be passed to the function. Defaults to None.
            **kwargs (dict[str, Any]): The keyword arguments to be passed to the function. Defaults to None.

        Returns:
            str: The identifier of the scheduled task.
        """

        # Initialize the ScheduledTaskBuilder
        builder: ScheduledTaskBuilder = ScheduledTaskBuilder()

        # Configure the ScheduledTaskBuilder
        (
            builder.with_function(value=function)
            .with_identifier()
            .with_interval(value=interval)
            .with_ending_time(value=ending_time)
            .with_starting_time(value=starting_time)
            .with_args(*args)
            .with_kwargs(**kwargs)
        )

        # Build the scheduled task
        scheduled_task: ScheduledTask = builder.build()

        # Add the scheduled task to the collection
        self._collection.add(scheduled_task)

        # Return the identifier of the scheduled task
        return scheduled_task.identifier

    def start(self) -> None:
        """
        Start the task scheduler.

        This method is used to start the task scheduler.

        Returns:
            None
        """

        # Check if the task scheduler is running
        if self._running:
            # Return early if the task scheduler is running
            return

        # Set the running flag to True
        self._running = True

        # Get the event loop
        self._loop: asyncio.AbstractEventLoop = self.get_loop()

        # Run the task scheduler
        self._loop.create_task(coro=self.run())

        # Check if the event loop is running
        if not self._loop.is_running():
            # Initialize the thread
            self._thread = threading.Thread(
                daemon=True,
                target=self._loop.run_forever,
            )

            # Start the thread
            self._thread.start()

    def stop(self) -> None:
        """
        Stop the task scheduler.

        This method is used to stop the task scheduler.

        Returns:
            None
        """

        # Check if the task scheduler is not running
        if not self._running:
            # Return early if the task scheduler is not running
            return

        # Set the running flag to False
        self._running = False

        # Cancel all tasks
        for task in asyncio.all_tasks(loop=self._loop):
            # Cancel the task
            task.cancel()

        # Run the shutdown asyncgens
        self._loop.run_until_complete(future=self._loop.shutdown_asyncgens())

        # Stop the thread
        self._thread.join()

        # Close the event loop
        self._loop.close()

    def unschedule(
        self,
        identifier: str,
    ) -> bool:
        """
        Unschedule a task.

        This method is used to unschedule a task.

        Args:
            identifier (str): The identifier of the scheduled task.

        Returns:
            bool: True if the scheduled task was unscheduled, False otherwise.
        """

        # Remove the scheduled task from the collection
        self._collection.remove(scheduled_task=identifier)

        # Return True
        return True
