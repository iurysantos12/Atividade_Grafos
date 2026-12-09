from .abstract_graph import AbstractGraph


class AdjacencyMatrixGraph(AbstractGraph):
    def __init__(self, numVertices: int) -> None:
        super().__init__(numVertices)
        self._matrix: list[list[float | None]] = [
            [None] * numVertices for _ in range(numVertices)
        ]

    def hasEdge(self, u: int, v: int) -> bool:
        self._validate_edge_indices(u, v)
        return self._matrix[u][v] is not None

    def addEdge(self, u: int, v: int) -> None:
        self._validate_edge_indices(u, v)
        if u == v:
            raise ValueError("Grafos simples não permitem laços (u == v).")
        if self._matrix[u][v] is None:
            self._matrix[u][v] = self.DEFAULT_EDGE_WEIGHT
            self._num_edges += 1

    def removeEdge(self, u: int, v: int) -> None:
        self._validate_edge_indices(u, v)
        if self._matrix[u][v] is not None:
            self._matrix[u][v] = None
            self._num_edges -= 1

    def setEdgeWeight(self, u: int, v: int, w: float) -> None:
        self._validate_existing_edge(u, v)
        self._matrix[u][v] = float(w)

    def getEdgeWeight(self, u: int, v: int) -> float:
        self._validate_existing_edge(u, v)
        return float(self._matrix[u][v])  # type: ignore[arg-type]