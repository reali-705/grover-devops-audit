"""Módulo responsável pelo Operador de Difusão (amplificação de amplitude) de Grover."""

from qiskit import QuantumCircuit
from qiskit.circuit.library import MCMTGate, ZGate


def build_diffuser(num_qubits: int) -> QuantumCircuit:
    """Constrói o operador de difusão de Grover para ``num_qubits`` qubits.

    O difusor reflete os estados em torno da amplitude média do estado de
    superposição uniforme |s> = H^{\\otimes n}|0\rangle^n, amplificando a amplitude
    do estado marcado pelo oráculo e reduzindo a dos demais estados.

    Implementação padrão:
        U_s = H^{\\otimes n} X^{\\otimes n} (MCZ) X^{\\otimes n} H^{\\otimes n}

    Args:
        num_qubits: Quantidade de qubits do espaço de busca (deve ser >= 1).

    Returns:
        Circuito quântico representando o operador de difusão.

    Raises:
        ValueError: Se ``num_qubits`` for menor que 1.
    """
    if num_qubits < 1:
        raise ValueError(
            f"Número de qubits inválido para o difusor: {num_qubits}. Informe um valor >= 1."
        )

    qubits = list(range(num_qubits))
    diffuser = QuantumCircuit(num_qubits, name=f"Diffuser({num_qubits}q)")

    # 1. Leva da base computacional para a superposição uniforme
    diffuser.h(qubits)  # pyright: ignore[reportUnknownMemberType]

    # 2. Inverte os qubits para isolar |00...0> como estado de referência da reflexão
    diffuser.x(qubits)  # pyright: ignore[reportUnknownMemberType]

    # 3. Aplica inversão de fase condicional em |11...1> (equivalente a |00...0> após X)
    if num_qubits == 1:
        diffuser.z(0)  # pyright: ignore[reportUnknownMemberType]
    else:
        mcz = MCMTGate(ZGate(), num_ctrl_qubits=num_qubits - 1, num_target_qubits=1)
        diffuser.append(mcz, qubits)  # pyright: ignore[reportUnknownMemberType]

    # 4. Desfaz as portas X e retorna à base computacional via Hadamard
    diffuser.x(qubits)  # pyright: ignore[reportUnknownMemberType]
    diffuser.h(qubits)  # pyright: ignore[reportUnknownMemberType]

    return diffuser
