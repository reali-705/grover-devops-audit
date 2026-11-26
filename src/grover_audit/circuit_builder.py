"""Módulo responsável pela montagem do circuito completo do Algoritmo de Grover."""

import math

from qiskit import QuantumCircuit

from grover_audit.diffuser import build_diffuser
from grover_audit.oracle import build_phase_oracle, validate_target_state


def compute_optimal_iterations(num_qubits: int, num_solutions: int = 1) -> int:
    """Calcula o número ótimo de iterações de Grover para ``num_qubits`` qubits.

    Utiliza a fórmula clássica:
        k = floor((pi / 4) * sqrt(N / M))
    onde N = 2^num_qubits é o tamanho do espaço de busca e M é a quantidade de
    estados-alvo (padrão M = 1).

    Args:
        num_qubits: Quantidade de qubits do espaço de busca (>= 1).
        num_solutions: Número de estados-alvo marcados (>= 1 e < 2^num_qubits).

    Returns:
        Quantidade recomendada de iterações (mínimo de 1 para espaços >= 2 estados).

    Raises:
        ValueError: Se ``num_qubits < 1``, ``num_solutions < 1`` ou
            ``num_solutions >= 2^num_qubits``.
    """
    if num_qubits < 1:
        raise ValueError(
            f"Número de qubits inválido: {num_qubits}. Informe um valor >= 1."
        )

    search_space_size = 2**num_qubits
    if num_solutions < 1 or num_solutions >= search_space_size:
        raise ValueError(
            f"Quantidade de soluções inválida ({num_solutions}) para espaço de tamanho "
            f"{search_space_size} ({num_qubits} qubits)."
        )

    if num_qubits == 1:
        return 1

    ratio = search_space_size / num_solutions
    iterations = math.floor((math.pi / 4.0) * math.sqrt(ratio))
    return max(1, iterations)


def build_grover_circuit(
    target_state: str,
    iterations: int | None = None,
    include_measurements: bool = False,
) -> tuple[QuantumCircuit, int]:
    """Constrói o circuito completo de Grover para buscar ``target_state``.

    Args:
        target_state: Bitstring do estado-alvo (ex.: '11' ou '101').
        iterations: Número explícito de iterações de oráculo + difusor. Se ``None``,
            calcula automaticamente o valor ótimo.
        include_measurements: Se ``True``, anexa portas de medição (`measure_all`)
            ao final do circuito para execução em simuladores baseados em *shots*.
            Mantenha ``False`` quando for inspecionar ``Statevector`` puro.

    Returns:
        Tupla ``(circuit, applied_iterations)`` contendo o circuito montado e o
        número de iterações aplicadas.

    Raises:
        ValueError: Se ``target_state`` for inválido ou ``iterations < 0``.
    """
    num_qubits = validate_target_state(target_state)

    if iterations is None:
        applied_iterations = compute_optimal_iterations(num_qubits=num_qubits)
    else:
        if iterations < 0:
            raise ValueError(
                f"Número de iterações não pode ser negativo: {iterations}."
            )
        applied_iterations = iterations

    oracle = build_phase_oracle(target_state)
    diffuser = build_diffuser(num_qubits)

    circuit = QuantumCircuit(
        num_qubits, name=f"Grover({target_state}, k={applied_iterations})"
    )

    # 1. Inicialização em superposição uniforme |s> = H^{\otimes n}|0\rangle^n
    circuit.h(range(num_qubits))  # pyright: ignore[reportUnknownMemberType]

    # 2. Repetição do bloco (Oráculo -> Difusor)
    for _ in range(applied_iterations):
        circuit.compose(oracle, qubits=range(num_qubits), inplace=True)  # pyright: ignore[reportUnknownMemberType]
        circuit.compose(diffuser, qubits=range(num_qubits), inplace=True)  # pyright: ignore[reportUnknownMemberType]

    # 3. Medição opcional (essencial desativar antes de usar Statevector)
    if include_measurements:
        circuit.measure_all()

    return circuit, applied_iterations
