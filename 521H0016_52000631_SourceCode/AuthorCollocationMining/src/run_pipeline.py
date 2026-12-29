"""Bộ điều phối dòng lệnh (CLI) chạy trọn vẹn pipeline 12 bước từ thu thập dữ liệu đến thực nghiệm."""

from __future__ import annotations

import argparse

from src.step01_collect_corpus import collect_all_works
from src.step02_extract_preprocess import run_step02
from src.step03_tokenize_pos import run_step03
from src.step04_split_seqdb import run_step04
from src.step11_experiments import run_all_experiments


def main() -> None:
    """Phân tích tham số dòng lệnh và tuần tự kích hoạt các bước trong pipeline."""
    parser = argparse.ArgumentParser(
        description="Run the Author-Specific Collocation Mining pipeline."
    )
    # Cờ bỏ qua Bước 1 khi đã có sẵn 48 tệp PDF và metadata.csv
    parser.add_argument(
        "--skip-collect",
        action="store_true",
        help="Skip Step 1 (Wikisource download & PDF generation) if corpus already exists.",
    )
    # Cờ chỉ chạy lại Bước 11 từ dữ liệu đã tách từ và Sequence DB có sẵn (tiết kiệm thời gian)
    parser.add_argument(
        "--experiments-only",
        action="store_true",
        help="Run Step 11 experiments directly from existing tokens.jsonl & SPMF DBs.",
    )
    args = parser.parse_args()

    # Tầng 1 (Bước 1 -> Bước 4): Thu thập -> Trích xuất PDF -> Tách từ/POS -> Chia tập & tạo SPMF DB
    if not args.experiments_only:
        if not args.skip_collect:
            collect_all_works()
        run_step02()
        run_step03()
        run_step04()

    # Tầng 2 & Tầng 3 (Bước 5 -> Bước 11): Khai phá CM-SPAM, đếm 3 đại lượng, lọc, tính điểm, đánh giá & vẽ biểu đồ
    run_all_experiments()


if __name__ == "__main__":
    main()
