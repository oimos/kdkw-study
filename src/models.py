from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BookInput(BaseModel):
    # processor.py が product_id をキーに使うため必須
    product_id: str
    title: str
    description: str = ""


class LLMGeneratedTags(BaseModel):
    # main/config に出てくるフィールド名を“雰囲気で”用意（最低限）
    d_catchphrase: str = ""
    d_keywords: str = ""         # カンマ区切り想定
    d_summary: str = ""
    a_genre: str = ""
    a_target_age: str = ""
    a_emotion: str = ""
    a_target_gender: str = ""


class MetadataTags(BaseModel):
    series_base_title: str = ""
    volume_number: Optional[int] = None
    processed_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    @classmethod
    def create_with_timestamp(cls, series_base_title: str, volume_number: Optional[int]):
        return cls(series_base_title=series_base_title, volume_number=volume_number)


class BookOutput(BaseModel):
    # 入力を保持
    product_id: str
    title: str
    description: str = ""

    # 生成タグ（簡略）
    d_catchphrase: str = ""
    d_keywords: str = ""
    d_summary: str = ""
    a_genre: str = ""
    a_target_age: str = ""
    a_emotion: str = ""
    a_target_gender: str = ""

    # メタ情報
    series_base_title: str = ""
    volume_number: Optional[int] = None
    processed_at: str = ""

    # graph出力欄（processor.py が代入する）
    g_related_books: str = ""
    g_centrality_score: str = ""
    g_suggested_tags: str = ""
    g_tag_cluster: str = ""

    # 例として processor.py が読む可能性がある
    has_placeholder_image: bool = False

    def is_processed(self) -> bool:
        # 学習用：何かしら genre などが入ってれば処理済み扱い
        return any([self.a_genre, self.d_keywords, self.d_summary])

    @classmethod
    def from_input_and_tags(
        cls,
        book_input: BookInput,
        llm_tags: Optional[LLMGeneratedTags],
        metadata_tags: MetadataTags,
    ) -> "BookOutput":
        data = {
            "product_id": book_input.product_id,
            "title": book_input.title,
            "description": book_input.description,
            "series_base_title": metadata_tags.series_base_title,
            "volume_number": metadata_tags.volume_number,
            "processed_at": metadata_tags.processed_at,
        }
        if llm_tags:
            data.update(llm_tags.model_dump())
        return cls(**data)


class ProcessingSummary(BaseModel):
    total_records: int = 0
    newly_processed: int = 0
    skipped_already_processed: int = 0
    errors: int = 0
    series_unified: int = 0

    def to_log_string(self) -> str:
        return (
            f"total_records={self.total_records}, "
            f"newly_processed={self.newly_processed}, "
            f"skipped_already_processed={self.skipped_already_processed}, "
            f"errors={self.errors}, "
            f"series_unified={self.series_unified}"
        )


class MetadataTagsDummy(BaseModel):
    pass
