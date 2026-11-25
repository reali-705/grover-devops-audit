# Grover DevOps Target Lookup

Projeto didático e testável em Python com **Qiskit**, **Qiskit Aer** e **pytest** para demonstrar o funcionamento do **Algoritmo de Grover** aplicado à busca de um estado/alvo indexado em um cenário de auditoria e descoberta de infraestrutura (alinhado ao contexto de arquitetura, segurança e operações discutido na Atividade 1 da AV3).

## Objetivo do Projeto

Simular o Algoritmo de Grover sobre um espaço de busca de $2^n$ estados binários (por exemplo, $n = 2$ qubits $\rightarrow 4$ estados ou $n = 3$ qubits $\rightarrow 8$ estados), evidenciando:

1. **Oráculo de fase:** marcação do estado-alvo por inversão de fase.
2. **Difusor (amplificação de amplitude):** reflexão em torno da amplitude média para aumentar a probabilidade do alvo e reduzir a dos demais estados.
3. **Inspeção de estados e métricas:** análise de `Statevector` (amplitudes e probabilidades teóricas), contagens em `AerSimulator` (`shots`), taxa de acerto no alvo e métricas estruturais do circuito (`num_qubits`, `depth`, `count_ops`).
4. **Validação automatizada:** suíte de testes com `pytest` verificando comportamento do oráculo, amplificação de probabilidade e tratamento de entradas inválidas.

## Diretrizes para Agentes (VS Code / Copilot / Agentes Locais ou Cloud)

- **Linguagem e estilo:** escrever código, docstrings e comentários em português claro; usar *type hints* explícitos e funções pequenas e coesas.
- **Separação de responsabilidades:** manter a lógica quântica pura em `src/grover_audit/` (`oracle.py`, `diffuser.py`, `circuit_builder.py`, `inspector.py`, `runner.py`), a execução de demonstração em `scripts/run_demo.py` e os testes em `tests/`.
- **Reprodutibilidade:** evitar dependências implícitas de caminho absoluto; salvar gráficos e artefatos de execução em `outputs/` (com `.gitignore` configurado adequadamente para artefatos temporários, se necessário).
- **Testabilidade:** toda nova regra de oráculo, iteração ou métrica deve possuir cobertura correspondente em `tests/` executável via `pytest`.
- **Escopo disciplinado:** priorizar clareza didática e simplicidade de execução em simulação local; evitar complexidade desnecessária fora do escopo da atividade.

## Estrutura do Repositório

```text
grover-devops-audit/
├── README.md
├── pyproject.toml
├── .gitignore
├── src/
│   └── grover_audit/
│       ├── __init__.py
│       ├── oracle.py
│       ├── diffuser.py
│       ├── circuit_builder.py
│       ├── inspector.py
│       └── runner.py
├── scripts/
│   └── run_demo.py
├── outputs/
└── tests/
    ├── test_oracle.py
    ├── test_grover_amplification.py
    └── test_circuit_metrics.py
```

## Ambiente e Execução (Exemplo com `uv` / `venv`)

1. Criar e ativar o ambiente virtual e instalar dependências (`qiskit`, `qiskit-aer`, `matplotlib`, `pytest`):

   ```bash
   uv sync
   ```

2. Rodar os testes automatizados:

   ```bash
   uv run pytest -v
   ```

3. Executar a demonstração e inspecionar os resultados/gráficos:

   ```bash
   uv run python scripts/run_demo.py
   ```

## Contexto Acadêmico

Desenvolvido para a **Atividade 2 da AV3** da disciplina de **Introdução à Computação Quântica**, com foco em demonstração prática de codificação, inspeção de estados quânticos e testes no VS Code.
