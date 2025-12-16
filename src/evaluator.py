from typing import Any

from .models import BookOutput


async def run_evaluation(config: dict[str, Any], books: list[BookOutput], evaluation_json: str) -> None:
    # 学習用：評価はスキップして“ファイルだけ”出す
    import json
    from pathlib import Path

    Path(evaluation_json).parent.mkdir(parents=True, exist_ok=True)
    with open(evaluation_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "evaluated": len(books),
                "note": "stub evaluation (no LLM calls)",
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
