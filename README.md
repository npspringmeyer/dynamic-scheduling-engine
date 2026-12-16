# dynamic-scheduling-engine (Schedule Lab)

A local, deterministic baseline for resource-constrained multi-project scheduling. This is a starter implementation, not an optimal solver. All included data is generated and fictional.

## Quick start

Python 3.10+; no external Python packages required. Run from the repository root:

```sh
python -m unittest discover -s tests -v
python -m scheduler data/demo.json --output outputs/schedule.json
python -m scheduler.web --host 0.0.0.0 --port 8000
```

Open the forwarded port 8000 in Codespaces, or http://localhost:8000 locally. Keep the forwarded port private. The server is a development demo, not a production service. For strictly local use omit `--host` (defaults to loopback).

## Generate other fictional datasets

```sh
python -m scheduler.generate --tasks 100 --seed 123 --output data/custom.json
python -m scheduler data/custom.json --output outputs/custom.json
```

The browser supports up to 300 tasks; larger datasets can be run using the CLI. The generator uses five fictional projects, three shared resource pools, and two calendars. It does not yet represent the proposed 20-project/50-resource/10-calendar benchmark.

## Repository layout

- `scheduler/core.py`: problem parsing, topological ordering, dependency-only critical path, baseline serial scheduling and independent constraint validation.
- `scheduler/generate.py`: seeded synthetic task graphs.
- `scheduler/__main__.py`: JSON command-line interface.
- `scheduler/web.py`, `scheduler/static/index.html`: local browser demonstration.
- `data/demo.json`: reproducible 30-task fixture (seed 42).
- `tests/test_core.py`: deterministic tests and generated cases.
- `.devcontainer/devcontainer.json`: Codespaces configuration; not required for offline execution.
- `.github/workflows/tests.yml`: GitHub Actions tests.

## Technology Stack

### Current Implementation
- Python 3.10+
- Python standard library
- HTML, CSS, and JavaScript
- JSON-based data storage
- unittest
- GitHub Actions
- GitHub Codespaces

### Planned Extensions
- NumPy and SciPy for numerical computations,
  statistical analysis, and independent validation
- FastAPI for the backend API
- SQLite for persistent project and scenario storage
- Custom scheduling and optimization algorithms## Data model and assumptions

Input JSON has `horizon` (number of discrete days), `capacities` (resource pool to positive integer capacity), `calendars` (calendar to list of available zero-based days), and `tasks`. A task has `id`, `project`, `duration`, `predecessors`, `demands`, and `calendar`. Dependencies are finish-to-start with zero lag. Start is inclusive and finish exclusive. Tasks are nonpreemptive and must occupy consecutive available calendar days; they cannot pause over weekends. Resource capacities are constant; task calendar availability varies by day. Resources are aggregate renewable pools, not named people. The deterministic baseline uses lexicographic topological order and chooses the first feasible start. It does not prove infeasibility when placement fails and does not guarantee an optimal makespan. Critical path ignores calendars and resources and is a lower bound only.

## Future development

Possible extensions: calendar-aware critical paths, time-varying resource capacity, alternative priority rules, exact branch-and-bound, constraint propagation, local search, incremental disruption repair, schedule stability metrics, and Monte Carlo schedule risk. No such functionality is claimed in this version. The intended 1,000-task performance target has not been established by this MVP. Decide on benchmark workloads and compare against independent references before making performance claims.

## Moving to an offline desktop

The Python application has no network dependencies and can run directly without Codespaces or Docker. The `.devcontainer` and GitHub Actions configurations are for GitHub only. Export an archive of the source and use the authorized workspace upload procedure if permitted.

## Provenance

This starter was generated with AI assistance. Review, modify, and test it yourself before relying on it or sharing it. Confirm that its provenance and maturity meet any external program's existing-codebase rules. This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
