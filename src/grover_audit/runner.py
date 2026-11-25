"""Módulo responsável pela execução em simulador e geração de artefatos visuais."""

from dataclasses import dataclass
from pathlib import Path

import matplotlib
from qiskit import transpile
from qiskit_aer import AerSimulator

from grover_audit.circuit_builder import build_grover_circuit
from grover_audit.inspector import (
    StateInspectionReport,
    compute_target_hit_rate,
    inspect_statevector,
)

# Garante backend não-interativo para rodar em scripts, terminais e pipelines sem GUI
matplotlib.use("Agg")
import matplotlib.pyplot as plt


@dataclass(frozen=True)
class GroverSimulationResult:
    """Resultado consolidado da inspeção teórica e da simulação com shots."""

    target_state: str
    applied_iterations: int
    shots: int
    counts: dict[str, int]
    target_hit_rate: float
    state_report: StateInspectionReport
    circuit_image_path: Path | None
    histogram_image_path: Path | None


def run_grover_simulation(
    target_state: str,
    shots: int = 1024,
    iterations: int | None = None,
    seed: int | None = 42,
    output_dir: Path | None = None,
    save_plots: bool = True,
) -> GroverSimulationResult:
    """Executa a simulação de Grover no ``AerSimulator`` e gera artefatos opcionais.

    Args:
        target_state: Bitstring do estado-alvo (ex.: '11' ou '101').
        shots: Quantidade de execuções/medições no simulador (>= 1).
        iterations: Número explícito de iterações; se ``None``, usa o valor ótimo.
        seed: Semente para reprodutibilidade do simulador (opcional).
        output_dir: Pasta onde salvar os PNGs; se ``None``, usa ``./outputs`` na raiz.
        save_plots: Se ``True``, salva o diagrama do circuito e o histograma de contagens.

    Returns:
        ``GroverSimulationResult`` com contagens, taxa de acerto, relatório de estado
        e caminhos dos arquivos gerados.

    Raises:
        ValueError: Se ``shots < 1``.
    """
    if shots < 1:
        raise ValueError(
            f"Quantidade de shots inválida: {shots}. Informe um valor >= 1."
        )

    pure_circuit, applied_iterations = build_grover_circuit(
        target_state=target_state,
        iterations=iterations,
        include_measurements=False,
    )
    state_report = inspect_statevector(pure_circuit, target_state=target_state)

    measured_circuit, _ = build_grover_circuit(
        target_state=target_state,
        iterations=applied_iterations,
        include_measurements=True,
    )

    simulator = AerSimulator()
    compiled_circuit = transpile(measured_circuit, simulator)
    job = simulator.run(compiled_circuit, shots=shots, seed_simulator=seed)
    raw_counts = job.result().get_counts()
    counts = {str(state): int(freq) for state, freq in sorted(raw_counts.items())}
    hit_rate = compute_target_hit_rate(counts=counts, target_state=target_state)

    circuit_path: Path | None = None
    histogram_path: Path | None = None

    if save_plots:
        resolved_dir = output_dir or (Path(__file__).resolve().parents[2] / "outputs")
        resolved_dir.mkdir(parents=True, exist_ok=True)
        safe_tag = f"{target_state}_k{applied_iterations}"

        circuit_path = resolved_dir / f"grover_circuit_{safe_tag}.png"
        fig_circuit = measured_circuit.draw(output="mpl", fold=-1)
        fig_circuit.savefig(circuit_path, dpi=180, bbox_inches="tight")
        plt.close(fig_circuit)

        histogram_path = resolved_dir / f"grover_histogram_{safe_tag}.png"
        fig_hist, ax = plt.subplots(figsize=(8, 4.5))
        states = list(counts.keys())
        frequencies = [counts[s] for s in states]
        colors = ["#0D9488" if s == target_state else "#64748B" for s in states]

        bars = ax.bar(states, frequencies, color=colors)
        ax.set_title(
            f"Medições de Grover ({shots} shots) — Alvo: |{target_state}⟩ (k={applied_iterations})"
        )
        ax.set_xlabel("Estado da Base Computacional")
        ax.set_ylabel("Contagem de Shots")
        ax.grid(axis="y", linestyle="--", alpha=0.4)

        for bar, freq in zip(bars, frequencies):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(frequencies) * 0.015,
                str(freq),
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )

        fig_hist.tight_layout()
        fig_hist.savefig(histogram_path, dpi=180, bbox_inches="tight")
        plt.close(fig_hist)

    return GroverSimulationResult(
        target_state=target_state,
        applied_iterations=applied_iterations,
        shots=shots,
        counts=counts,
        target_hit_rate=hit_rate,
        state_report=state_report,
        circuit_image_path=circuit_path,
        histogram_image_path=histogram_path,
    )
