from typing import Any
import networkx as nx

from ..models import BookOutput


class BookGraphBuilder:
    def __init__(self, config: dict[str, Any]):
        self.config = config

    def build_from_books(self, books: list[BookOutput]) -> nx.Graph:
        g = nx.Graph()
        # 学習用：bookをノードとして追加するだけ
        for b in books:
            g.add_node(b.product_id)
        return g
