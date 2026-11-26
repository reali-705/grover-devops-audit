"""Módulo responsável pela inspeção de estados quânticos e métricas do circuito."""

from dataclasses import dataclass

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


@dataclass(frozen=True)
class StateInspectionReport:
    """Resumo estruturado da análise de estado e métricas de um circuito."""

    target_state: str
    num_qubits: int
    circuit_depth: int
    gate_counts: dict[str, int]
    amplitudes: dict[str, complex]
    probabilities: dict[str, float]
    target_probability: float
    dominant_state: str


def inspect_statevector(
    circuit: QuantumCircuit, target_state: str
) -> StateInspectionReport:
    """Inspeciona o vetor de estado puro de ``circuit`` antes de medições colapsarem o estado.

    Args:
        circuit: Circuito quântico sem portas de medição (`measure` / `measure_all`).
        target_state: Bitstring do estado-alvo buscado (ex.: '11' ou '101').

    Returns:
        ``StateInspectionReport`` com amplitudes complexas, probabilidades teóricas,
        probabilidade no alvo, estado dominante e métricas estruturais do circuito.

    Raises:
        ValueError: Se o circuito contiver operações de medição ou se o número
            de qubits não corresponder ao tamanho de ``target_state``.
    """
    ops = circuit.count_ops()
    if "measure" in ops:
        raise ValueError(
            "Não é possível inspecionar Statevector puro em um circuito que já possui "
            "portas de medição. Gere o circuito com include_measurements=False."
        )

    if circuit.num_qubits != len(target_state):
        raise ValueError(
            f"Número de qubits do circuito ({circuit.num_qubits}) não corresponde ao "
            f"tamanho do alvo '{target_state}' ({len(target_state)} bits)."
        )

    state = Statevector.from_instruction(circuit)
    raw_probs = state.probabilities_dict(decimals=6)  # pyright: ignore[reportUnknownVariableType, reportUnknownMemberType]
    raw_data = state.data

    num_states = 2**circuit.num_qubits
    amplitudes: dict[str, complex] = {}
    probabilities: dict[str, float] = {}

    for idx in range(num_states):
        bitstring = format(idx, f"0{circuit.num_qubits}b")
        amp = complex(raw_data[idx])
        prob = float(raw_probs.get(bitstring, abs(amp) ** 2))  # pyright: ignore[reportUnknownArgumentType, reportUnknownMemberType]
        amplitudes[bitstring] = amp
        probabilities[bitstring] = prob

    dominant_state = max(probabilities, key=lambda k: probabilities[k])
    target_probability = probabilities[target_state]
    normalized_ops = {str(k): int(v) for k, v in ops.items()}

    return StateInspectionReport(
        target_state=target_state,
        num_qubits=circuit.num_qubits,
        circuit_depth=int(circuit.depth()),  # pyright: ignore[reportUnknownMemberType]
        gate_counts=normalized_ops,
        amplitudes=amplitudes,
        probabilities=probabilities,
        target_probability=target_probability,
        dominant_state=dominant_state,
    )


def compute_target_hit_rate(counts: dict[str, int], target_state: str) -> float:
    """Calcula a proporção de *shots* que resultaram exatamente em ``target_state``.

    Args:
        counts: Dicionário de contagens retornado pelo simulador (ex.: {'11': 1024}).
        target_state: Bitstring do estado-alvo esperado.

    Returns:
        Taxa de acerto no intervalo [0.0, 1.0].

    Raises:
        ValueError: Se o total de *shots* for menor ou igual a zero.
    """
    total_shots = sum(counts.values())
    if total_shots <= 0:
        raise ValueError("O total de shots nas contagens deve ser maior que zero.")

    hits = counts.get(target_state, 0)
    return hits / total_shots
