"""Pacote ``grover_audit`` para simulação e inspeção do Algoritmo de Grover."""

from grover_audit.circuit_builder import (
    build_grover_circuit,
    compute_optimal_iterations,
)
from grover_audit.diffuser import build_diffuser
from grover_audit.inspector import (
    StateInspectionReport,
    compute_target_hit_rate,
    inspect_statevector,
)
from grover_audit.oracle import build_phase_oracle, validate_target_state
from grover_audit.runner import GroverSimulationResult, run_grover_simulation

__all__ = [
    "GroverSimulationResult",
    "StateInspectionReport",
    "build_diffuser",
    "build_grover_circuit",
    "build_phase_oracle",
    "compute_optimal_iterations",
    "compute_target_hit_rate",
    "inspect_statevector",
    "run_grover_simulation",
    "validate_target_state",
]
