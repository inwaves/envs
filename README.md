# envs

Shared task-world environments for local agent experiments.

`envs` owns reusable environment semantics: state objects, deterministic seeds,
tool execution, prompt-facing tool schemas, and offline outcome scoring. It does
not own model calls, docker orchestration, trace persistence, or eval batching;
those stay in the calling projects.

The current package includes:

- `envs.core`: a lightweight `TaskEnvironment` base class and neutral
  `ToolSchema`.
- `envs.office`: the office-productivity world used by Backstage Reasoning and
  SafeLoop.
