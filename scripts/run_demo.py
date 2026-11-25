"""Script de demonstração CLI para rodar a simulação de Grover no VS Code."""

import argparse
import sys
from pathlib import Path

# Garante que 'src/' seja encontrado mesmo ao rodar o script diretamente
ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from grover_audit.runner import run_grover_simulation


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Executa simulação do Algoritmo de Grover e gera artefatos em outputs/."
    )
    parser.add_argument(
        "--target",
        default="101",
        help="Bitstring do estado-alvo em binário (ex.: '11' para 2 qubits ou '101' para 3 qubits).",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=1024,
        help="Quantidade de medições/shots no AerSimulator (padrão: 1024).",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=None,
        help="Número de iterações de Grover (se omitido, usa o valor ótimo).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Semente do simulador para reprodutibilidade (padrão: 42).",
    )
    parser.add_argument(
        "--no-plots",
        action="store_true",
        help="Não salva os gráficos PNG em outputs/.",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    result = run_grover_simulation(
        target_state=args.target,
        shots=args.shots,
        iterations=args.iterations,
        seed=args.seed,
        save_plots=not args.no_plots,
    )

    report = result.state_report
    print("=== GROVER DEVOPS AUDIT — RELATÓRIO DE EXECUÇÃO ===")
    print(
        f"Alvo buscado           : |{result.target_state}⟩ ({report.num_qubits} qubits)"
    )
    print(f"Iterações aplicadas    : {result.applied_iterations}")
    print(
        f"Profundidade / Portas  : depth={report.circuit_depth} | ops={report.gate_counts}"
    )
    print(f"Prob. teórica no alvo : {report.target_probability:.4%}")
    print(f"Estado dominante (SV)  : |{report.dominant_state}⟩")
    print(f"Taxa de acerto ({result.shots}s): {result.target_hit_rate:.4%}")
    print(f"Contagens (shots)      : {result.counts}")
    print("\n--- Vetor de Estado (Amplitude e Probabilidade Teórica) ---")
    for bitstring in sorted(report.probabilities.keys()):
        amp = report.amplitudes[bitstring]
        prob = report.probabilities[bitstring]
        marker = " <-- ALVO" if bitstring == result.target_state else ""
        print(
            f"  |{bitstring}⟩ : amp={amp.real:+.4f}{amp.imag:+.4f}j | prob={prob:.4%}{marker}"
        )

    if result.circuit_image_path:
        print(f"\nCircuito salvo em      : {result.circuit_image_path}")
    if result.histogram_image_path:
        print(f"Histograma salvo em    : {result.histogram_image_path}")


if __name__ == "__main__":
    main()
