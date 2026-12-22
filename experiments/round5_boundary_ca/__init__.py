"""Round 5, lane 4: temporally correlated boundary processes for CA blocks.

The package provides exact finite-horizon boundary processes with the same
per-time reachable alphabets but different allowed trajectory languages, exact
coupled contextual quotients/replacements, robust alphabet abstractions,
sensor/actuator tasks and separate persistent/table/encoder/process accounting.
"""

from . import accounting, analysis, finite_state, processes, tasks

__all__ = ["accounting", "analysis", "finite_state", "processes", "tasks"]
