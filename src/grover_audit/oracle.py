"""Módulo responsável pela construção do Oráculo de Fase do Algoritmo de Grover."""

from qiskit import QuantumCircuit
from qiskit.circuit.library import MCMTGate, ZGate


def validate_target_state(target_state: str, num_qubits: int | None = None) -> int:
    """Valida a bitstring do estado-alvo e retorna o número de qubits correspondente.

    Args:
        target_state: Cadeia binária representando o alvo (ex.: '11' ou '101').
        num_qubits: Quantidade esperada de qubits. Se informado, deve coincidir
            com o comprimento de ``target_state``.

    Returns:
        Número de qubits validado.

    Raises:
        ValueError: Se a bitstring for vazia, contiver caracteres diferentes de '0'/'1'
            ou tiver tamanho incompatível com ``num_qubits``.
    """
    if not target_state or any(bit not in ("0", "1") for bit in target_state):
        raise ValueError(
            f"Estado-alvo inválido: '{target_state}'. Use apenas caracteres '0' e '1'."
        )

    inferred_qubits = len(target_state)
    if num_qubits is not None and inferred_qubits != num_qubits:
        raise ValueError(
            f"Incompatibilidade de tamanho: alvo '{target_state}' possui {inferred_qubits} bits, "
            f"mas o circuito exige {num_qubits} qubits."
        )

    return inferred_qubits


def build_phase_oracle(target_state: str) -> QuantumCircuit:
    """Constrói um oráculo de fase que inverte o sinal apenas do estado ``target_state``.

    Na convenção do Qiskit (little-endian), o qubit 0 corresponde ao bit mais à
    direita da string (LSB). O circuito aplica portas X nos qubits onde o bit alvo
    é '0', executa um Z multicontrolado (que aplica fase -1 apenas em |11...1>)
    e desfaz as portas X aplicadas.

    Args:
        target_state: Bitstring do índice/recurso vulnerável buscado (ex.: '11').

    Returns:
        Circuito quântico representando o operador unitário do oráculo U_w.
    """
    num_qubits = validate_target_state(target_state)
    oracle = QuantumCircuit(num_qubits, name=f"Oracle({target_state})")

    # Inverte a ordem da string para alinhar com a indexação little-endian do Qiskit:
    # reversed_bits[0] -> qubit 0 (LSB); reversed_bits[-1] -> qubit n-1 (MSB)
    reversed_bits = target_state[::-1]

    # 1. Mapeia o estado-alvo para |11...1> aplicando X onde o bit alvo é '0'
    zero_bit_qubits = [idx for idx, bit in enumerate(reversed_bits) if bit == "0"]
    for qubit in zero_bit_qubits:
        oracle.x(qubit)  # pyright: ignore[reportUnknownMemberType]

    # 2. Aplica fase -1 exclusivamente ao estado |11...1>
    if num_qubits == 1:
        oracle.z(0)  # pyright: ignore[reportUnknownMemberType]
    else:
        mcz = MCMTGate(ZGate(), num_ctrl_qubits=num_qubits - 1, num_target_qubits=1)
        oracle.append(mcz, list(range(num_qubits)))  # pyright: ignore[reportUnknownMemberType]

    # 3. Descomputação (uncompute): restaura a base original
    for qubit in zero_bit_qubits:
        oracle.x(qubit)  # pyright: ignore[reportUnknownMemberType]

    return oracle
