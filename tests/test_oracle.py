"""Testes unitários para o módulo ``grover_audit.oracle``."""

import numpy as np
import pytest
from grover_audit.oracle import build_phase_oracle, validate_target_state
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


@pytest.mark.parametrize("target_state", ["00", "01", "10", "11", "101", "0110"])
def test_oracle_inverts_only_target_phase(target_state: str) -> None:
    """Verifica se o oráculo inverte o sinal apenas da amplitude do estado-alvo."""
    num_qubits = len(target_state)
    circuit = QuantumCircuit(num_qubits)
    circuit.h(range(num_qubits))  # type: ignore[reportUnknownMemberType]
    circuit.compose(build_phase_oracle(target_state), inplace=True)  # pyright: ignore[reportUnknownMemberType]

    state = Statevector.from_instruction(circuit)
    expected_amp = 1.0 / np.sqrt(2**num_qubits)

    for idx in range(2**num_qubits):
        bitstring = format(idx, f"0{num_qubits}b")
        amp = state.data[idx]
        if bitstring == target_state:
            assert np.isclose(amp, -expected_amp), (
                f"Esperado -{expected_amp} no alvo |{target_state}⟩, obtido {amp}."
            )
        else:
            assert np.isclose(amp, expected_amp), (
                f"Esperado +{expected_amp} no não-alvo |{bitstring}⟩, obtido {amp}."
            )


@pytest.mark.parametrize("invalid_target", ["", "102", "abc", "1 0"])
def test_validate_target_state_rejects_invalid_strings(invalid_target: str) -> None:
    """Garante que entradas vazias ou não binárias disparem ValueError."""
    with pytest.raises(ValueError):
        validate_target_state(invalid_target)


def test_validate_target_state_rejects_mismatched_qubit_count() -> None:
    """Garante erro explícito quando o tamanho da bitstring difere de num_qubits."""
    with pytest.raises(ValueError):
        validate_target_state("101", num_qubits=2)
