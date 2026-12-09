from abc import ABC, abstractmethod
from collections import deque
import xml.etree.ElementTree as ET
from xml.dom import minidom


class AbstractGraph(ABC):
    DEFAULT_VERTEX_WEIGHT: float = 0.0
    DEFAULT_EDGE_WEIGHT: float = 1.0

    def __init__(self, num_vertices: int) -> None:
        if not isinstance(num_vertices, int) or isinstance(num_vertices, bool) or num_vertices <= 0:
            raise ValueError("O número de vértices deve ser um inteiro positivo.")
        self._num_vertices: int = num_vertices
        self._num_edges: int = 0
        self._vertex_weights: list[float] = [self.DEFAULT_VERTEX_WEIGHT] * num_vertices

    def _validate_vertex(self, v: int) -> None:
        if not isinstance(v, int) or isinstance(v, bool) or v < 0 or v >= self._num_vertices:
            raise IndexError(f"Índice de vértice inválido: {v}. Esperado entre 0 e {self._num_vertices - 1}.")

    def _validate_edge_indices(self, u: int, v: int) -> None:
        self._validate_vertex(u)
        self._validate_vertex(v)

    def _validate_existing_edge(self, u: int, v: int) -> None:
        self._validate_edge_indices(u, v)
        if not self.hasEdge(u, v):
            raise ValueError(f"A aresta ({u}, {v}) não existe no grafo.")

    # --- Consultas básicas ---
    def getVertexCount(self) -> int:
        return self._num_vertices

    def getEdgeCount(self) -> int:
        return self._num_edges

    @abstractmethod
    def hasEdge(self, u: int, v: int) -> bool:
        pass

    @abstractmethod
    def addEdge(self, u: int, v: int) -> None:
        pass

    @abstractmethod
    def removeEdge(self, u: int, v: int) -> None:
        pass

    # --- Relações entre vértices e arestas ---
    def isSuccessor(self, u: int, v: int) -> bool:
        return self.hasEdge(u, v)

    def isPredecessor(self, u: int, v: int) -> bool:
        return self.hasEdge(u, v)

    def isDivergent(self, u1: int, v1: int, u2: int, v2: int) -> bool:
        self._validate_edge_indices(u1, v1)
        self._validate_edge_indices(u2, v2)
        if not (self.hasEdge(u1, v1) and self.hasEdge(u2, v2)):
            return False
        return u1 == u2 and v1 != v2

    def isConvergent(self, u1: int, v1: int, u2: int, v2: int) -> bool:
        self._validate_edge_indices(u1, v1)
        self._validate_edge_indices(u2, v2)
        if not (self.hasEdge(u1, v1) and self.hasEdge(u2, v2)):
            return False
        return v1 == v2 and u1 != u2

    def isIncident(self, u: int, v: int, x: int) -> bool:
        self._validate_edge_indices(u, v)
        self._validate_vertex(x)
        if not self.hasEdge(u, v):
            return False
        return x == u or x == v

    # --- Graus ---
    def getVertexInDegree(self, u: int) -> int:
        self._validate_vertex(u)
        return sum(1 for src in range(self._num_vertices) if self.hasEdge(src, u))

    def getVertexOutDegree(self, u: int) -> int:
        self._validate_vertex(u)
        return sum(1 for dst in range(self._num_vertices) if self.hasEdge(u, dst))

    # --- Pesos ---
    def setVertexWeight(self, v: int, w: float) -> None:
        self._validate_vertex(v)
        self._vertex_weights[v] = float(w)

    def getVertexWeight(self, v: int) -> float:
        self._validate_vertex(v)
        return self._vertex_weights[v]

    @abstractmethod
    def setEdgeWeight(self, u: int, v: int, w: float) -> None:
        pass

    @abstractmethod
    def getEdgeWeight(self, u: int, v: int) -> float:
        pass

    # --- Propriedades estruturais ---
    def isEmptyGraph(self) -> bool:
        return self._num_edges == 0

    def isCompleteGraph(self) -> bool:
        max_directed_edges = self._num_vertices * (self._num_vertices - 1)
        return self._num_edges == max_directed_edges

    def isConnected(self) -> bool:
        """Verifica conectividade fraca (desconsiderando orientação das arestas)."""
        if self._num_vertices <= 1:
            return True

        visited = [False] * self._num_vertices
        queue = deque([0])
        visited[0] = True
        visited_count = 1

        while queue:
            curr = queue.popleft()
            for neighbor in range(self._num_vertices):
                if not visited[neighbor] and (self.hasEdge(curr, neighbor) or self.hasEdge(neighbor, curr)):
                    visited[neighbor] = True
                    visited_count += 1
                    queue.append(neighbor)

        return visited_count == self._num_vertices

    # --- Exportação Gephi (GEXF 1.2) ---
    def exportToGEPHI(self, path: str) -> None:
        gexf = ET.Element(
            "gexf",
            {
                "xmlns": "http://www.gexf.net/1.2draft",
                "version": "1.2",
            },
        )
        graph_el = ET.SubElement(
            gexf,
            "graph",
            {
                "mode": "static",
                "defaultedgetype": "directed",
            },
        )

        # Atributo customizado para peso dos vértices
        attributes_el = ET.SubElement(graph_el, "attributes", {"class": "node"})
        ET.SubElement(
            attributes_el,
            "attribute",
            {"id": "0", "title": "vertex_weight", "type": "double"},
        )

        nodes_el = ET.SubElement(graph_el, "nodes")
        for v in range(self._num_vertices):
            node_el = ET.SubElement(nodes_el, "node", {"id": str(v), "label": str(v)})
            attvalues_el = ET.SubElement(node_el, "attvalues")
            ET.SubElement(
                attvalues_el,
                "attvalue",
                {"for": "0", "value": str(self.getVertexWeight(v))},
            )

        edges_el = ET.SubElement(graph_el, "edges")
        edge_id = 0
        for u in range(self._num_vertices):
            for v in range(self._num_vertices):
                if self.hasEdge(u, v):
                    ET.SubElement(
                        edges_el,
                        "edge",
                        {
                            "id": str(edge_id),
                            "source": str(u),
                            "target": str(v),
                            "weight": str(self.getEdgeWeight(u, v)),
                        },
                    )
                    edge_id += 1

        raw_xml = ET.tostring(gexf, encoding="utf-8")
        pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")
        with open(path, "wb") as f:
            f.write(pretty_xml)