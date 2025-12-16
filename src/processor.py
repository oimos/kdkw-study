"""
processor モジュール（学習用の最小実装）

main.py が import している関数だけ提供する:
- run_processor
- read_output_csv
- save_output_csv
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .models import BookInput, BookOutput, ProcessingSummary
from .llm_client import LLMClient

logger = logging.getLogger("book_tagger")


def read_output_csv(file_path: str) -> list[BookOutput]:
    path = Path(file_path)
    if not path.exists():
        logger.info(f"既存の出力CSVなし: {file_path}")
        return []

    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    books: list[BookOutput] = []
    for _, row in df.iterrows():
        row_dict = row.to_dict()
        # boolっぽい列があれば変換（なくてもOK）
        if "has_placeholder_image" in row_dict:
            row_dict["has_placeholder_image"] = (
                str(row_dict["has_placeholder_image"]).lower() in ("true", "1", "yes")
            )
        try:
            books.append(BookOutput(**row_dict))
        except Exception as e:
            logger.warning(f"行のパースに失敗: {e}")
    return books


def save_output_csv(books: list[BookOutput], file_path: str) -> None:
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([b.model_dump() for b in books])
    df.to_csv(file_path, index=False, encoding="utf-8")
    logger.info(f"出力CSV保存完了: {file_path} ({len(books)}件)")


def read_input_csv(file_path: str) -> list[BookInput]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"入力CSVが見つかりません: {file_path}")
    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
    books: list[BookInput] = []
    for _, row in df.iterrows():
        try:
            books.append(BookInput(**row.to_dict()))
        except Exception as e:
            logger.warning(f"行のパースに失敗: {e}")
    return books


async def run_processor(config: dict[str, Any]) -> ProcessingSummary:
    """
    学習用の簡易プロセッサ:
    - input.csv を読む
    - LLMClient(スタブ)でタグ生成
    - output.csv に保存
    - summary を返す
    """
    paths = config.get("paths", {})
    input_csv = paths.get("input_csv", "data/input.csv")
    output_csv = paths.get("output_csv", "data/output_phase1.csv")

    summary = ProcessingSummary()

    input_books = read_input_csv(input_csv)
    summary.total_records = len(input_books)

    llm = LLMClient(config)

    outputs: list[BookOutput] = []
    results = await llm.generate_tags_batch(input_books)
    for book_input, llm_tags in results:
        out = BookOutput.from_input_and_tags(
            book_input=book_input,
            llm_tags=llm_tags,
            metadata_tags=__dummy_metadata(book_input.title),
        )
        outputs.append(out)
        if llm_tags is None:
            summary.errors += 1
        else:
            summary.newly_processed += 1

    save_output_csv(outputs, output_csv)
    return summary


def __dummy_metadata(title: str):
    # models.MetadataTags を直接 import しても良いが、
    # 依存を減らすため BookOutput.from_input_and_tags が要求する形だけ作る
    from .models import MetadataTags
    return MetadataTags.create_with_timestamp(series_base_title=title, volume_number=None)
