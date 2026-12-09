from graph_lib import AdjacencyMatrixGraph, AdjacencyListGraph


def demonstrar(nome: str, grafo) -> None:
    print(f"\n=== {nome} ===")
    print("Vazio inicialmente?", grafo.isEmptyGraph())

    grafo.addEdge(0, 1)
    grafo.addEdge(0, 2)
    grafo.addEdge(1, 3)
    grafo.addEdge(2, 3)

    grafo.setVertexWeight(0, 10.0)
    grafo.setEdgeWeight(0, 1, 2.5)
    grafo.setEdgeWeight(1, 3, 4.0)

    print(f"Vértices: {grafo.getVertexCount()} | Arestas: {grafo.getEdgeCount()}")
    print("1 é sucessor de 0?", grafo.isSuccessor(0, 1))
    print("0 é predecessor de 1?", grafo.isPredecessor(0, 1))
    print("(0,1) e (0,2) são divergentes?", grafo.isDivergent(0, 1, 0, 2))
    print("(1,3) e (2,3) são convergentes?", grafo.isConvergent(1, 3, 2, 3))
    print("3 é incidente a (1,3)?", grafo.isIncident(1, 3, 3))
    print("Grau saída(0):", grafo.getVertexOutDegree(0), "| Grau entrada(3):", grafo.getVertexInDegree(3))
    print("Peso vértice 0:", grafo.getVertexWeight(0), "| Peso aresta (0,1):", grafo.getEdgeWeight(0, 1))
    print("Fracamente conexo?", grafo.isConnected())
    print("Completo?", grafo.isCompleteGraph())

    arquivo = f"saida_{nome.lower().replace(' ', '_')}.gexf"
    grafo.exportToGEPHI(arquivo)
    print(f"Exportado para Gephi: {arquivo}")


if __name__ == "__main__":
    demonstrar("Matriz de Adjacencia", AdjacencyMatrixGraph(4))
    demonstrar("Lista de Adjacencia", AdjacencyListGraph(4))