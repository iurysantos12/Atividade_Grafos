# Biblioteca de Grafos e Análise de Redes de Colaboração no GitHub

Trabalho Prático da disciplina de **Teoria de Grafos e Computabilidade** (PUC Minas - 2026/2).

## Estrutura do Projeto (Etapa 1)
- `graph_lib/`: Biblioteca própria para grafos simples e direcionados (`AbstractGraph`, `AdjacencyMatrixGraph`, `AdjacencyListGraph`).
- `tests/`: Testes unitários cobrindo casos-limite, exceções e equivalência entre representações.
- `demo_etapa1.py`: Script de demonstração das operações e exportação para o Gephi (`.gexf`).

## Decisões de Implementação
- **Peso inicial de vértices:** `0.0`
- **Peso inicial de arestas:** `1.0`
- **Exportação:** Formato padrão GEXF 1.2 compatível com Gephi.

## Como Executar
Rodar os testes unitários:
```bash
python -m unittest discover -s tests -v