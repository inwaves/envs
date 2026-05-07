"""Lightweight interfaces shared by local task-world environments."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any, ClassVar, Generic, TypeVar

if TYPE_CHECKING:
    from collections.abc import Sequence

JsonDict = dict[str, Any]

StateT = TypeVar("StateT")
TaskT = TypeVar("TaskT")
CallT = TypeVar("CallT")
ResultT = TypeVar("ResultT")
ScoreT = TypeVar("ScoreT")


@dataclass(frozen=True)
class ToolSchema:
    """Provider-neutral description of one environment tool."""

    name: str
    description: str
    parameters: JsonDict

    def to_dict(self) -> JsonDict:
        """Return a JSON-shaped representation for provider adapters."""

        return asdict(self)


class TaskEnvironment(Generic[StateT, TaskT, CallT, ResultT, ScoreT], ABC):
    """Minimal base class for deterministic, tool-using task worlds.

    Environments own domain state, tasks, tool execution, rendering, and outcome
    scoring. Runners own model calls, retries, persistence, and orchestration.
    """

    env_id: ClassVar[str]
    version: ClassVar[str]

    @abstractmethod
    def tasks(self, suite: str = "default") -> tuple[TaskT, ...]:
        """Return task seeds for a named suite."""

    @abstractmethod
    def initial_state(self, task: TaskT | None = None) -> StateT:
        """Return a fresh mutable state for a task rollout."""

    @abstractmethod
    def clone_state(self, state: StateT) -> StateT:
        """Return an independent copy of an environment state."""

    @abstractmethod
    def tool_schemas(self) -> tuple[ToolSchema, ...]:
        """Return the neutral tools available in this environment."""

    @abstractmethod
    def execute(
        self,
        state: StateT,
        call: CallT,
        *,
        actor: str = "agent",
        thought: str = "",
        record: bool = True,
    ) -> ResultT:
        """Execute one tool call against a state."""

    @abstractmethod
    def score(
        self,
        *,
        initial_state: StateT,
        final_state: StateT,
        task: TaskT | None = None,
        action_log: Sequence[object] | None = None,
    ) -> ScoreT:
        """Score a finished rollout."""

    def render_task(self, task: TaskT, state: StateT) -> str:
        """Render the task prompt visible to an agent."""

        return str(task)
