import json
import os
from github_analysis import (
    GitHubCollector,
    CollaborationNetworkBuilder,
    weighted_pagerank,
    brandes_betweenness_centrality,
    top_k_users,
)


def compute_density(num_vertices: int, num_edges: int) -> float:
    if num_vertices <= 1:
        return 0.0
    return num_edges / (num_vertices * (num_vertices - 1))


def main() -> None:
    repo = "tiangolo/fastapi"
    raw_path = "data/raw_interactions.json"
    output_dir = "output_gephi"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Coleta (usa cache local se já tiver sido baixado)
    if os.path.exists(raw_path):
        print(f"Carregando dados já coletados de '{raw_path}'...")
        with open(raw_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        collector = GitHubCollector(repo=repo)
        payload = collector.collect(max_items=150, output_path=raw_path)

    records = payload["records"]
    print(f"Total de issues/PRs analisados: {len(records)}")

    # 2. Construção dos 4 grafos usando graph_lib
    builder = CollaborationNetworkBuilder(records)
    networks = builder.build_all_networks()
    print(f"Total de colaboradores humanos únicos (vértices): {len(builder.users)}\n")

    # 3. Análise estrutural + Algoritmos + Exportação Gephi
    for net_name, graph in networks.items():
        v_count = graph.getVertexCount()
        e_count = graph.getEdgeCount()
        density = compute_density(v_count, e_count)
        connected = graph.isConnected()

        pr_scores = weighted_pagerank(graph)
        bc_scores = brandes_betweenness_centrality(graph, normalized=True)

        # Armazena o PageRank como peso dos vértices na biblioteca
        for v in range(v_count):
            graph.setVertexWeight(v, pr_scores[v])

        gexf_path = os.path.join(output_dir, f"fastapi_{net_name}.gexf")
        builder.export_named_gephi(
            graph,
            gexf_path,
            pagerank_scores=pr_scores,
            betweenness_scores=bc_scores,
        )

        print(f"============================================================")
        print(f"REDE: {net_name.upper()}")
        print(f"Vértices: {v_count} | Arestas: {e_count} | Densidade: {density:.6f} | Fracamente conexo: {connected}")
        print(f"Arquivo Gephi gerado: {gexf_path}")

        print("\nTop 10 - PageRank (Autoridade / Prestígio):")
        for rank_idx, (user, score) in enumerate(top_k_users(pr_scores, builder.id_to_user, k=10), start=1):
            print(f"  {rank_idx:2d}. {user:<25} {score:.6f}")

        print("\nTop 10 - Centralidade de Intermediação (Betweenness / Pontes):")
        for rank_idx, (user, score) in enumerate(top_k_users(bc_scores, builder.id_to_user, k=10), start=1):
            print(f"  {rank_idx:2d}. {user:<25} {score:.6f}")
        print()


if __name__ == "__main__":
    main()