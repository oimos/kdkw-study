from typing import Any
import json
from pathlib import Path
import networkx as nx


class GraphAnalyzer:
    def __init__(self, graph: nx.Graph, builder: Any, config: dict[str, Any]):
        self.graph = graph
        self.builder = builder
        self.config = config
        self._centrality = {}

    def run_all_analysis(self) -> None:
        # 学習用：degree中心性っぽいもの
        self._centrality = {n: float(d) for n, d in dict(self.graph.degree()).items()}

    def get_related_books_str(self, product_id: str) -> str:
        return ""

    def get_centrality_score_str(self, product_id: str) -> str:
        v = self._centrality.get(product_id, 0.0)
        return f"{v:.3f}"

    def get_suggested_tags_str(self, product_id: str) -> str:
        return ""

    def get_tag_cluster_str(self, product_id: str) -> str:
        return ""


def save_graph_reports(analyzer: GraphAnalyzer, config: dict[str, Any]) -> None:
    path = config.get("paths", {}).get("graph_report_json", "data/graph_analysis_report.json")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"centrality": analyzer._centrality}, f, ensure_ascii=False, indent=2)
