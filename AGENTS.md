# AGENTS.md — flext-observability

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_observability` · deps: `flext-cli`, `flext-core`

## Overview

Enterprise monitoring, metrics & telemetry. Used by the Singer taps/targets for run
telemetry.

## Structure

```text
src/flext_observability/
├── api.py            # FlextObservability facade
├── services/         # monitoring, performance, logging integration, custom metrics,
│                     #   context, sampling, health, error handling, HTTP instrumentation
├── constants.py typings.py protocols.py models.py utilities.py   # AUTO-GENERATED facets
└── _config.py _settings.py
```

## Code Map

| Symbol               | Kind    | Location  | Role                                                                                          |
| -------------------- | ------- | --------- | --------------------------------------------------------------------------------------------- |
| `FlextObservability` | class   | `api.py`  | facade: `flext_metric`, `flext_trace`, `flext_alert`, `flext_health_check`, `flext_log_entry` |
| nested models        | classes | `_models` | `Metric`, `Trace`, `Alert`, `HealthCheck`, `LogEntry`                                         |

## Conventions (specific to this package)

- Metric type/ID/labels are normalized by private helpers **before** model creation —
  construct through the facade, not the models directly.
- Structured logging flows through the `flext-core` logger factory; never call
  `structlog.get_logger` directly.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
