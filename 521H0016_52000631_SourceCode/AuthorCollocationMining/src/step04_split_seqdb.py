"""Bước 4: Kiểm tra chia tập ở cấp TÁC PHẨM (chống rò rỉ dữ liệu) và xây dựng Cơ sở dữ liệu chuỗi SPMF.

Tuân thủ nghiêm ngặt thiết kế chống Topic Confusion & Zero Test Leakage (Báo cáo Mục 3.3):
- Đơn vị chia tập là TÁC PHẨM (`work_id`): một tác phẩm tuyệt đối không xuất hiện ở > 1 tập (train/dev/test).
- Từ điển mã hóa số nguyên (`vocab_token_to_id.json`) chỉ xây dựng DUY NHẤT từ tập Train.
- Dấu câu (`<PUNCT> = 1`) và từ ngoài từ điển (`<OOV> = 2`) VẪN ĐƯỢC GIỮ NGUYÊN vị trí trong chuỗi
  để bảo toàn khoảng cách (gap) chính xác giữa các từ, nhưng sẽ bị loại khỏi tập mẫu ứng viên ở Bước 5.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from src.config import CORPUS_DIR, PROCESSED_DIR, ensure_dirs

# Hai mã giữ chỗ (reserved tokens) chiếm vị trí tính gap nhưng không bao giờ được chọn làm thành phần mẫu
OOV_TOKEN = "<OOV>"
PUNCT_PLACEHOLDER = "<PUNCT>"


def verify_work_level_splits(records: list[dict[str, Any]]) -> dict[str, dict[str, set[str]]]:
    """Kiểm tra bất biến chia tập ở cấp tác phẩm: không có `work_id` nào thuộc quá 1 split.

    Nếu phát hiện bất kỳ tác phẩm nào bị rò rỉ giữa train/dev/test sẽ ném ValueError ngay lập tức.
    """
    work_to_splits: dict[str, set[str]] = defaultdict(set)
    author_splits: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))

    for rec in records:
        w = rec["work_id"]
        sp = rec["split"]
        a = rec["author_id"]
        work_to_splits[w].add(sp)
        author_splits[a][sp].add(w)

    # Tìm tất cả các work_id xuất hiện ở từ 2 tập trở lên
    leaked = {w: sps for w, sps in work_to_splits.items() if len(sps) > 1}
    if leaked:
        raise ValueError(f"Work-level split leakage detected: {leaked}")
    return author_splits


def build_train_vocabulary(
    train_records: list[dict[str, Any]],
    lowercase: bool = True,
) -> tuple[dict[str, int], dict[int, str]]:
    """Xây dựng bảng ánh xạ từ <-> ID số nguyên dương một cách tất định CHỈ TỪ TẬP TRAIN.

    Quy ước ID:
    - ID 1: dành riêng cho `<PUNCT>` (dấu câu — giữ đúng slot vị trí tính gap, không được khai phá).
    - ID 2: dành riêng cho `<OOV>` (từ ngoài từ điển ở Dev/Test — giữ slot vị trí, không được khai phá).
    - ID >= 3: các từ vựng thực sự trong tập Train, sắp xếp theo thứ tự từ điển để đảm bảo tái lập 100%.
    """
    vocab_words: set[str] = set()
    for rec in train_records:
        for tok in rec["tokens"]:
            if tok["is_punct"]:
                continue
            form = tok["match_form"] if lowercase else tok["orig_form"]
            vocab_words.add(form)

    token_to_id: dict[str, int] = {PUNCT_PLACEHOLDER: 1, OOV_TOKEN: 2}
    # Sắp xếp sorted() để mỗi lần chạy lại luôn sinh ra cùng một bộ ID
    for idx, word in enumerate(sorted(vocab_words), start=3):
        token_to_id[word] = idx

    id_to_token = {v: k for k, v in token_to_id.items()}
    return token_to_id, id_to_token


def encode_sentence_to_spmf(
    tokens: list[dict[str, Any]],
    token_to_id: dict[str, int],
    lowercase: bool = True,
) -> list[int]:
    """Mã hóa một câu đã tách từ thành dãy số nguyên dương cho SPMF.

    Mọi token (kể cả dấu câu và OOV) đều giữ nguyên chỉ số vị trí để tránh kéo sát 2 từ ngăn bởi dấu phẩy.
    """
    seq: list[int] = []
    for tok in tokens:
        if tok["is_punct"]:
            seq.append(token_to_id[PUNCT_PLACEHOLDER])
        else:
            form = tok["match_form"] if lowercase else tok["orig_form"]
            seq.append(token_to_id.get(form, token_to_id[OOV_TOKEN]))
    return seq


def write_spmf_sequence_file(
    records: list[dict[str, Any]],
    token_to_id: dict[str, int],
    out_path: Path,
    lowercase: bool = True,
) -> list[str]:
    """Xuất danh sách câu ra tệp định dạng chuẩn SPMF (`id1 -1 id2 -1 ... -1 -2`).

    Trong định dạng SPMF:
    - Mỗi từ là một itemset đơn (single-item itemset), kết thúc itemset bằng `-1`.
    - Mỗi câu là một chuỗi (sequence), kết thúc chuỗi bằng `-2`.
    Trả về danh sách `sent_id` tương ứng với chỉ số dòng (SID 0-based của SPMF).
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sent_ids: list[str] = []
    lines: list[str] = []
    for rec in records:
        seq = encode_sentence_to_spmf(rec["tokens"], token_to_id, lowercase=lowercase)
        if not seq:
            continue
        sent_ids.append(rec["sent_id"])
        lines.append(" -1 ".join(str(x) for x in seq) + " -1 -2")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return sent_ids


def run_step04(lowercase: bool = True) -> dict[str, Any]:
    """Chạy Bước 4: kiểm tra không rò rỉ split, xây từ điển Train và xuất 4 tệp `train_<author>.spmf`."""
    ensure_dirs()
    tokens_path = CORPUS_DIR / "tokens.jsonl"
    records = [json.loads(ln) for ln in tokens_path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    # Kiểm tra chắc chắn không có work_id nào trùng giữa train/dev/test
    author_splits = verify_work_level_splits(records)
    # Chỉ lấy câu thuộc tập Train để tạo từ điển và cơ sở dữ liệu khai phá
    train_records = [r for r in records if r["split"] == "train"]

    token_to_id, id_to_token = build_train_vocabulary(train_records, lowercase=lowercase)
    seqdb_dir = PROCESSED_DIR / "seqdb"
    seqdb_dir.mkdir(parents=True, exist_ok=True)

    (seqdb_dir / "vocab_token_to_id.json").write_text(
        json.dumps(token_to_id, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    split_summary: dict[str, Any] = {
        "vocab_size_words": len(token_to_id) - 2,  # Trừ 2 mã giữ chỗ <PUNCT> và <OOV>
        "reserved_ids": {PUNCT_PLACEHOLDER: 1, OOV_TOKEN: 2},
        "authors": {},
    }

    # Gom các câu tập Train theo từng tác giả để xuất 4 tệp SPMF độc lập
    by_author_train: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in train_records:
        by_author_train[r["author_id"]].append(r)

    for author_id, recs in sorted(by_author_train.items()):
        spmf_file = seqdb_dir / f"train_{author_id}.spmf"
        sids = write_spmf_sequence_file(recs, token_to_id, spmf_file, lowercase=lowercase)
        # Lưu kèm ánh xạ SID -> sent_id để truy ngược kết quả #SID của SPMF về câu gốc
        (seqdb_dir / f"train_{author_id}_sids.json").write_text(
            json.dumps(sids, ensure_ascii=False), encoding="utf-8"
        )
        split_summary["authors"][author_id] = {
            "train_works": sorted(author_splits[author_id]["train"]),
            "dev_works": sorted(author_splits[author_id]["dev"]),
            "test_works": sorted(author_splits[author_id]["test"]),
            "train_sentences": len(sids),
        }

    (PROCESSED_DIR / "split_summary.json").write_text(
        json.dumps(split_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"[Step 4] Verified work-level splits (zero leakage). "
        f"Train vocab = {split_summary['vocab_size_words']} words. Wrote SPMF DBs -> {seqdb_dir}"
    )
    return split_summary


if __name__ == "__main__":
    run_step04()
