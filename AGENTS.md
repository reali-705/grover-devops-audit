# Contexto do Projeto: Grover DevOps Target Lookup

## Objetivo

Implementar um projeto didático e testável em Python usando **Qiskit** e **Qiskit Aer** para simular o **Algoritmo de Grover** aplicado à busca de um alvo específico em um espaço indexado de recursos/endpoints de infraestrutura (ex.: 2 ou 3 qubits representando $2^n$ alvos indexados em binário, como `|11>`).

## Stack e Ferramentas

- Python 3.12+ (gerenciado com `uv` ou ambiente virtual local no VS Code)
- `qiskit`, `qiskit-aer`, `matplotlib`
- `pytest` para testes automatizados
- `ruff` (opcional) para padronização de código

## Requisitos de Arquitetura e Análise de Estados

1. Separar responsabilidades em módulos limpos dentro de `src/grover_audit/`:
   - `oracle.py`: oráculo de fase marcando um estado-alvo binário específico (validando tamanho da bitstring e número de qubits).
   - `diffuser.py`: operador de reflexão em torno da média (difusor de Grover).
   - `circuit_builder.py`: montagem do circuito de Grover com cálculo de iterações ótimas $\lfloor \frac{\pi}{4}\sqrt{2^n} \rfloor$ e opção de medir ou manter estado puro para inspeção.
   - `inspector.py`: extração de `Statevector`, amplitudes, probabilidades teóricas, métricas do circuito (`num_qubits`, `depth`, `count_ops`) e taxa de sucesso nos `shots` do `AerSimulator`.
   - `runner.py`: execução da simulação e exportação de visualizações em `outputs/` (diagrama do circuito e histograma de medições) para uso em slides/prints.
2. Escrever testes unitários em `tests/` com `pytest` cobrindo:
   - Comportamento do oráculo e inversão de fase no estado-alvo.
   - Amplificação de probabilidade do estado-alvo acima de um limiar esperado após as iterações de Grover.
   - Validação de entradas inválidas (ex.: alvo com tamanho incompatível com `num_qubits`).
3. Manter código claro, bem tipado e comentado em português, pronto para demonstração em vídeo e publicação em repositório público no GitHub.
