"""Testes para métricas estruturais do circuito e validações de entrada."""

import pytest
from grover_audit.circuit_builder import (
    build_grover_circuit,
    compute_optimal_iterations,
)
from grover_audit.diffuser import build_diffuser
from grover_audit.inspector import compute_target_hit_rate, inspect_statevector


def test_compute_optimal_iterations_values() -> None:
    """Verifica a fórmula floor((pi/4) * sqrt(2^n)) para tamanhos comuns."""
    assert compute_optimal_iterations(2) == 1
    assert compute_optimal_iterations(3) == 2
    assert compute_optimal_iterations(4) == 3


def test_circuit_depth_increases_with_iterations() -> None:
    """Confirma que mais iterações aumentam a profundidade e contagem de portas."""
    c1, _ = build_grover_circuit("101", iterations=1, include_measurements=False)
    c2, _ = build_grover_circuit("101", iterations=2, include_measurements=False)

    assert c2.depth() > c1.depth()  # pyright: ignore[reportUnknownMemberType]
    assert sum(c2.count_ops().values()) > sum(c1.count_ops().values())


def test_inspector_rejects_measured_circuit() -> None:
    """Inspecionar Statevector puro deve falhar se o circuito já contiver medições."""
    measured_circuit, _ = build_grover_circuit("11", include_measurements=True)
    with pytest.raises(ValueError, match="medição"):
        inspect_statevector(measured_circuit, target_state="11")


def test_invalid_inputs_raise_value_error() -> None:
    """Valida erros em parâmetros negativos ou vazios nos módulos."""
    with pytest.raises(ValueError):
        build_diffuser(0)
    with pytest.raises(ValueError):
        build_grover_circuit("11", iterations=-1)
    with pytest.raises(ValueError):
        compute_target_hit_rate({}, target_state="11")
