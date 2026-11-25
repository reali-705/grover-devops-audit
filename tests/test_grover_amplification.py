"""Testes de amplificação de amplitude e simulação para o Algoritmo de Grover."""

import numpy as np
import pytest
from grover_audit.circuit_builder import build_grover_circuit
from grover_audit.inspector import inspect_statevector
from grover_audit.runner import run_grover_simulation


@pytest.mark.parametrize("target_state", ["00", "01", "10", "11"])
def test_grover_two_qubits_reaches_unit_probability(target_state: str) -> None:
    """Para N=4 (2 qubits) e 1 iteração ótima, Grover atinge 100% no alvo."""
    circuit, iterations = build_grover_circuit(target_state, include_measurements=False)
    report = inspect_statevector(circuit, target_state=target_state)

    assert iterations == 1
    assert report.dominant_state == target_state
    assert np.isclose(report.target_probability, 1.0, atol=1e-6)


@pytest.mark.parametrize("target_state", ["000", "101", "111"])
def test_grover_three_qubits_amplifies_target_above_94_percent(
    target_state: str,
) -> None:
    """Para N=8 (3 qubits) e 2 iterações ótimas, a probabilidade teórica supera 94%."""
    circuit, iterations = build_grover_circuit(target_state, include_measurements=False)
    report = inspect_statevector(circuit, target_state=target_state)

    assert iterations == 2
    assert report.dominant_state == target_state
    assert report.target_probability > 0.94


def test_runner_simulation_hits_target_consistently() -> None:
    """Valida a execução ponta a ponta no AerSimulator sem salvar gráficos em disco."""
    result = run_grover_simulation(
        target_state="101",
        shots=1024,
        seed=42,
        save_plots=False,
    )

    assert result.applied_iterations == 2
    assert result.target_hit_rate > 0.90
    assert max(result.counts, key=lambda k: result.counts[k]) == "101"
