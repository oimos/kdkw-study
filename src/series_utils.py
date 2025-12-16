import re
from typing import Optional, Tuple

from .models import BookOutput


def get_series_base_title(title: str) -> str:
    # "xxx 1巻" みたいな末尾を雑に削る
    return re.sub(r"\s*\d+巻.*$", "", title).strip()


def get_volume_number(title: str) -> Optional[int]:
    m = re.search(r"(\d+)巻", title)
    return int(m.group(1)) if m else None


def unify_series_tags(
    books: list[BookOutput],
    target_fields: list[str],
    min_series_count: int = 2,
    unification_method: str = "most_frequent",
    tiebreak_method: str = "first_volume",
) -> Tuple[list[BookOutput], int]:
    # 学習用：何もしない（統一処理は後で理解）
    return books, 0
