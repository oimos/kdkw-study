import asyncio
from typing import Any, List, Optional, Tuple

from .models import BookInput, LLMGeneratedTags


class LLMClient:
    def __init__(self, config: dict[str, Any]):
        self.config = config

    async def generate_tags_batch(
        self, books: List[BookInput]
    ) -> List[Tuple[BookInput, Optional[LLMGeneratedTags]]]:
        # 学習用：擬似的に“処理っぽい”待ちを入れる
        await asyncio.sleep(0.05)

        results: List[Tuple[BookInput, Optional[LLMGeneratedTags]]] = []
        for b in books:
            # 学習用の固定タグ（本来はLLM応答）
            tags = LLMGeneratedTags(
                d_catchphrase=f"{b.title}の魅力を一言で",
                d_keywords="学習,サンプル,Python",
                d_summary=f"{b.title}の要約です。",
                a_genre="技術書",
                a_target_age="全年齢",
                a_emotion="ワクワク",
                a_target_gender="指定なし",
            )
            results.append((b, tags))
        return results
