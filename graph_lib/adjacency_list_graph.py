from .abstract_graph import AbstractGraph


class AdjacencyListGraph(AbstractGraph):
    def __init__(self, numVertices: int) -> None:
        super().__init__(numVertices)
        self._adj: list[dict[int, float]] = [{} for _ in range(numVertices)]
        self._in_degrees: list[int] = [0] * numVertices

    def hasEdge(self, u: int, v: int) -> bool:
        self._validate_edge_indices(u, v)
        return v in self._adj[u]

    def addEdge(self, u: int, v: int) -> None:
        self._validate_edge_indices(u, v)
        if u == v:
            raise ValueError("Grafos simples não permitem laços (u == v).")
        if v not in self._adj[u]:
            self._adj[u][v] = self.DEFAULT_EDGE_WEIGHT
            self._num_edges += 1
            self._in_degrees[v] += 1

    def removeEdge(self, u: int, v: int) -> None:
        self._validate_edge_indices(u, v)
        if v in self._adj[u]:
            del self._adj[u][v]
            self._num_edges -= 1
            self._in_degrees[v] -= 1

    def getVertexOutDegree(self, u: int) -> int:
        self._validate_vertex(u)
        return len(self._adj[u])

    def getVertexInDegree(self, u: int) -> int:
        self._validate_vertex(u)
        return self._in_degrees[u]

    def setEdgeWeight(self, u: int, v: int, w: float) -> None:
        self._validate_existing_edge(u, v)
        self._adj[u][v] = float(w)

    def getEdgeWeight(self, u: int, v: int) -> float:
        self._validate_existing_edge(u, v)
        return self._adj[u][v]