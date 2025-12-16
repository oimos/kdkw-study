"""
エントリーポイントモジュール

アプリケーションのメインエントリーポイント。
CLI引数の処理とサマリー出力を担当する。
"""

import argparse
import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

from .processor import run_processor, read_output_csv
from .utils import load_config, setup_logging


def parse_args() -> argparse.Namespace:
    """
    コマンドライン引数をパースする
    """
    parser = argparse.ArgumentParser(
        description="書籍データに対してAIを用いて構造化メタデータを付与する",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python -m src.main
  python -m src.main --input data/input.csv
  python -m src.main --evaluate
  python -m src.main --evaluate-only
  python -m src.main --graph-only
        """,
    )

    parser.add_argument(
        "--config",
        "-c",
        type=str,
        default="config.yaml",
        help="設定ファイルのパス",
    )

    parser.add_argument(
        "--input",
        "-i",
        type=str,
        default=None,
        help="入力CSVファイルのパス（設定を上書き）",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="出力CSVファイルのパス（設定を上書き）",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="ドライラン（処理は行わない）",
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="詳細ログを出力する",
    )

    parser.add_argument(
        "--evaluate",
        "-e",
        action="store_true",
        help="タグ生成後に評価を実行する",
    )

    parser.add_argument(
        "--evaluate-only",
        action="store_true",
        help="既存結果に対して評価のみ実行",
    )

    parser.add_argument(
        "--graph-only",
        action="store_true",
        help="既存結果に対してグラフ分析のみ実行",
    )

    return parser.parse_args()


async def run_evaluation_async(config: dict, output_csv: str, evaluation_json: str) -> None:
    """
    評価を非同期で実行する
    """
    from .evaluator import run_evaluation

    books = read_output_csv(output_csv)
    if not books:
        raise ValueError(f"出力CSVが空または存在しません: {output_csv}")

    await run_evaluation(config, books, evaluation_json)


async def run_graph_analysis_async(config: dict, output_csv: str) -> None:
    """
    グラフ分析を非同期で実行する
    """
    from .graph.builder import BookGraphBuilder
    from .graph.analyzer import GraphAnalyzer, save_graph_reports
    from .processor import save_output_csv

    books = read_output_csv(output_csv)
    if not books:
        raise ValueError(f"出力CSVが空または存在しません: {output_csv}")

    builder = BookGraphBuilder(config)
    graph = builder.build_from_books(books)

    analyzer = GraphAnalyzer(graph, builder, config)
    analyzer.run_all_analysis()

    for book in books:
        if not book.is_processed():
            continue
        book.g_related_books = analyzer.get_related_books_str(book.product_id)
        book.g_centrality_score = analyzer.get_centrality_score_str(book.product_id)
        book.g_suggested_tags = analyzer.get_suggested_tags_str(book.product_id)
        book.g_tag_cluster = analyzer.get_tag_cluster_str(book.product_id)

    save_output_csv(books, output_csv)
    save_graph_reports(analyzer, config)


def main() -> int:
    """
    メイン関数
    """
    load_dotenv()

    args = parse_args()

    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1

    # CLI引数で設定を上書き
    if args.input:
        config.setdefault("paths", {})["input_csv"] = args.input
    if args.output:
        config.setdefault("paths", {})["output_csv"] = args.output
    if args.verbose:
        config.setdefault("logging", {})["level"] = "DEBUG"

    logger = setup_logging(config)
    logger.info("書籍メタデータタグ付けアプリケーション開始")

    paths = config.get("paths", {})
    input_csv = paths.get("input_csv", "data/input.csv")
    output_csv = paths.get("output_csv", "data/output_phase1.csv")
    report_json = paths.get("report_json", "data/tag_frequency_report.json")
    evaluation_json = paths.get("evaluation_json", "data/evaluation_report.json")

    logger.info(f"入力CSV: {input_csv}")
    logger.info(f"出力CSV: {output_csv}")
    logger.info(f"レポート: {report_json}")

    if args.dry_run:
        logger.info("ドライランモード: 処理は実行されません")
        return 0

    try:
        if args.graph_only:
            logger.info("グラフ分析のみモード")
            if not Path(output_csv).exists():
                logger.error("出力CSVが存在しません")
                return 1
            asyncio.run(run_graph_analysis_async(config, output_csv))
            return 0

        if args.evaluate_only:
            logger.info("評価のみモード")
            if not Path(output_csv).exists():
                logger.error("出力CSVが存在しません")
                return 1
            asyncio.run(run_evaluation_async(config, output_csv, evaluation_json))
            return 0

        if not Path(input_csv).exists():
            logger.error("入力CSVが存在しません")
            return 1

        summary = asyncio.run(run_processor(config))

        logger.info("=" * 50)
        logger.info(summary.to_log_string())
        logger.info("=" * 50)

        logger.info("タグ生成完了")
        return 0

    except KeyboardInterrupt:
        logger.warning("処理が中断されました")
        return 130

    except Exception as e:
        logger.exception(f"予期せぬエラーが発生しました: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

