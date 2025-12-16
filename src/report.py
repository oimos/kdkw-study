import json
from collections import Counter
from pathlib import Path
from typing import Any

from .models import BookOutput


def generate_and_save_report(books: list[BookOutput], report_json_path: str) -> None:
    keywords = []
    for b in books:
        if b.d_keywords:
            keywords.extend([k.strip() for k in b.d_keywords.split(",") if k.strip()])

    c = Counter(keywords)
    Path(report_json_path).parent.mkdir(parents=True, exist_ok=True)
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump({"keyword_frequency": c.most_common()}, f, ensure_ascii=False, indent=2)
