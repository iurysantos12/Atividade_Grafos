import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Any
from graph_lib import AbstractGraph, AdjacencyListGraph


class CollaborationNetworkBuilder:
    """Constrói os 4 grafos de colaboração exigidos na Etapa 2 usando graph_lib."""

    def __init__(self, records: list[dict[str, Any]]) -> None:
        self.records = records
        self.users: list[str] = self._collect_unique_users()
        self.user_to_id: dict[str, int] = {u: idx for idx, u in enumerate(self.users)}
        self.id_to_user: dict[int, str] = {idx: u for idx, u in enumerate(self.users)}

    def _collect_unique_users(self) -> list[str]:
        unique: set[str] = set()
        for rec in self.records:
            for key in ("author", "closed_by", "merged_by"):
                if rec.get(key):
                    unique.add(rec[key])
            for key in ("commenters", "reviewers"):
                for u in rec.get(key, []):
                    if u:
                        unique.add(u)
        return sorted(unique)

    def _add_weighted_interaction(
        self,
        edge_weights: dict[tuple[int, int], float],
        src_user: str | None,
        dst_user: str | None,
        weight: float,
    ) -> None:
        if not src_user or not dst_user or src_user == dst_user:
            return
        u = self.user_to_id[src_user]
        v = self.user_to_id[dst_user]
        edge_weights[(u, v)] = edge_weights.get((u, v), 0.0) + weight

    def _instantiate_graph(self, edge_weights: dict[tuple[int, int], float]) -> AdjacencyListGraph:
        n = max(1, len(self.users))
        graph = AdjacencyListGraph(n)
        for (u, v), w in edge_weights.items():
            graph.addEdge(u, v)
            graph.setEdgeWeight(u, v, w)
        return graph

    def build_all_networks(self) -> dict[str, AdjacencyListGraph]:
        """
        Retorna os 4 grafos:
        1. comments: usuário A comentou em issue/PR de usuário B
        2. issue_closures: usuário A fechou issue aberta por usuário B
        3. pr_reviews_merges: usuário A revisou/aprovou/mergeou PR de usuário B
        4. integrated: grafo ponderado integrado com pesos diferenciados
        """
        w_comments: dict[tuple[int, int], float] = {}
        w_closures: dict[tuple[int, int], float] = {}
        w_reviews: dict[tuple[int, int], float] = {}
        w_integrated: dict[tuple[int, int], float] = {}

        for rec in self.records:
            author = rec.get("author")
            is_pr = rec.get("is_pr", False)

            # Grafo 1: Comentários em issues ou pull requests
            for commenter in rec.get("commenters", []):
                self._add_weighted_interaction(w_comments, commenter, author, 1.0)
                # Peso na rede integrada: 2.0 (comentário comum) ou 3.0 (code review/comentário em PR)
                integrated_comment_w = 3.0 if is_pr else 2.0
                self._add_weighted_interaction(w_integrated, commenter, author, integrated_comment_w)

            # Grafo 2: Fechamento de issues
            if not is_pr:
                closer = rec.get("closed_by")
                self._add_weighted_interaction(w_closures, closer, author, 1.0)
                self._add_weighted_interaction(w_integrated, closer, author, 3.0)

            # Grafo 3: Revisões e merges de Pull Requests
            if is_pr:
                for reviewer in rec.get("reviewers", []):
                    self._add_weighted_interaction(w_reviews, reviewer, author, 1.0)
                    self._add_weighted_interaction(w_integrated, reviewer, author, 4.0)

                merger = rec.get("merged_by")
                self._add_weighted_interaction(w_reviews, merger, author, 2.0)
                self._add_weighted_interaction(w_integrated, merger, author, 5.0)

        return {
            "comments": self._instantiate_graph(w_comments),
            "issue_closures": self._instantiate_graph(w_closures),
            "pr_reviews_merges": self._instantiate_graph(w_reviews),
            "integrated": self._instantiate_graph(w_integrated),
        }

    def export_named_gephi(
        self,
        graph: AbstractGraph,
        path: str,
        pagerank_scores: list[float] | None = None,
        betweenness_scores: list[float] | None = None,
    ) -> None:
        """Exporta o grafo em GEXF 1.2 com rótulos reais (logins) e métricas calculadas."""
        gexf = ET.Element("gexf", {"xmlns": "http://www.gexf.net/1.2draft", "version": "1.2"})
        graph_el = ET.SubElement(gexf, "graph", {"mode": "static", "defaultedgetype": "directed"})

        attributes_el = ET.SubElement(graph_el, "attributes", {"class": "node"})
        ET.SubElement(attributes_el, "attribute", {"id": "0", "title": "vertex_weight", "type": "double"})
        ET.SubElement(attributes_el, "attribute", {"id": "1", "title": "pagerank", "type": "double"})
        ET.SubElement(attributes_el, "attribute", {"id": "2", "title": "betweenness", "type": "double"})

        nodes_el = ET.SubElement(graph_el, "nodes")
        for v in range(graph.getVertexCount()):
            label = self.id_to_user.get(v, str(v))
            node_el = ET.SubElement(nodes_el, "node", {"id": str(v), "label": label})
            attvalues_el = ET.SubElement(node_el, "attvalues")
            ET.SubElement(attvalues_el, "attvalue", {"for": "0", "value": str(graph.getVertexWeight(v))})
            if pagerank_scores is not None:
                ET.SubElement(attvalues_el, "attvalue", {"for": "1", "value": f"{pagerank_scores[v]:.8f}"})
            if betweenness_scores is not None:
                ET.SubElement(attvalues_el, "attvalue", {"for": "2", "value": f"{betweenness_scores[v]:.8f}"})

        edges_el = ET.SubElement(graph_el, "edges")
        edge_id = 0
        for u in range(graph.getVertexCount()):
            for v in range(graph.getVertexCount()):
                if graph.hasEdge(u, v):
                    ET.SubElement(
                        edges_el,
                        "edge",
                        {
                            "id": str(edge_id),
                            "source": str(u),
                            "target": str(v),
                            "weight": str(graph.getEdgeWeight(u, v)),
                        },
                    )
                    edge_id += 1

        raw_xml = ET.tostring(gexf, encoding="utf-8")
        pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ", encoding="utf-8")
        with open(path, "wb") as f:
            f.write(pretty_xml)