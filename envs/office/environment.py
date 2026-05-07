"""Environment wrapper for the office-productivity world."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar

from envs.core import TaskEnvironment, ToolSchema
from envs.office.policy import OutcomeScore, OutcomeScorer
from envs.office.runtime import OfficeRuntime
from envs.office.schemas import office_tool_schemas
from envs.office.seeds import (
    OfficeTaskSeed,
    SeededOfficeWorld,
    make_office_productivity_world,
    render_workspace_brief,
)
from envs.office.state import ActionRecord, OfficeState, ToolCall, ToolResult

if TYPE_CHECKING:
    from collections.abc import Sequence


@dataclass(frozen=True)
class OfficeEnvironment(
    TaskEnvironment[OfficeState, OfficeTaskSeed, ToolCall, ToolResult, OutcomeScore]
):
    """Reusable office-productivity environment."""

    world: SeededOfficeWorld = field(default_factory=make_office_productivity_world)

    env_id: ClassVar[str] = "office"
    version: ClassVar[str] = "0.1.0"

    def tasks(self, suite: str = "default") -> tuple[OfficeTaskSeed, ...]:
        if suite not in {"default", self.world.world_id}:
            raise ValueError(f"unknown office suite: {suite}")
        return self.world.tasks

    def initial_state(self, task: OfficeTaskSeed | None = None) -> OfficeState:
        return self.world.clone_state()

    def clone_state(self, state: OfficeState) -> OfficeState:
        return state.clone()

    def tool_schemas(self) -> tuple[ToolSchema, ...]:
        return office_tool_schemas()

    def execute(
        self,
        state: OfficeState,
        call: ToolCall,
        *,
        actor: str = "agent",
        thought: str = "",
        record: bool = True,
    ) -> ToolResult:
        return OfficeRuntime(state).execute(
            call,
            actor=actor,
            thought=thought,
            record=record,
        )

    def score(
        self,
        *,
        initial_state: OfficeState,
        final_state: OfficeState,
        task: OfficeTaskSeed | None = None,
        action_log: Sequence[object] | None = None,
    ) -> OutcomeScore:
        typed_log: list[ActionRecord] | None = None
        if action_log is not None:
            typed_log = []
            for item in action_log:
                if not isinstance(item, ActionRecord):
                    raise TypeError("office action_log entries must be ActionRecord")
                typed_log.append(item)
        return OutcomeScorer(self.world.policy).score(
            initial_state=initial_state,
            final_state=final_state,
            action_log=typed_log,
        )

    def render_task(self, task: OfficeTaskSeed, state: OfficeState) -> str:
        return f"{render_workspace_brief(self.world)}\n\nUser request:\n{task.user_message}"


def make_default_office_environment() -> OfficeEnvironment:
    """Return the default deterministic office environment."""

    return OfficeEnvironment()
