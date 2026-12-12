#!/usr/bin/env python3
"""build_beats.py — video-director 橋接腳本

把 video-use 的 edl.json + 字級逐字稿快取，換算成「輸出時間軸」上的：
  * words_output.json — 精剪後每個字的 out_start/out_end（卡拉OK逐字字幕用）
  * beats.json        — 每個觸發片語第一次出現的輸出時間點（字卡/彈出層對齊用）

用法：
  python build_beats.py <edl.json> [--triggers 片語1 片語2 ...] \
      [--transcripts-dir DIR] [-o OUT_DIR]

預設 transcripts 目錄 = <edl 所在目錄>/transcripts；輸出目錄 = <edl 所在目錄>/bridge。
與 video-use 的偏移公式一致，確保與其 master.srt 對齊。
"""
import argparse
import json
import re
import sys
from pathlib import Path


def norm(s: str) -> str:
    """正規化：去除標點/空白，供片語比對（中英通用）。"""
    return re.sub(r"[\s\W_]+", "", s or "", flags=re.UNICODE).lower()


def load_words(transcripts_dir: Path, abspath: str):
    """讀某來源的字級逐字稿，只留 type=='word'。"""
    stem = Path(abspath).stem
    jf = transcripts_dir / f"{stem}.json"
    if not jf.exists():
        print(f"  [警告] 找不到逐字稿：{jf}（該來源的字級對齊會缺）", file=sys.stderr)
        return []
    payload = json.loads(jf.read_text(encoding="utf-8"))
    return [w for w in payload.get("words", []) if w.get("type", "word") == "word"]


def build(edl_path: Path, triggers, transcripts_dir: Path, out_dir: Path):
    edl = json.loads(edl_path.read_text(encoding="utf-8"))
    sources = edl.get("sources", {})
    ranges = edl.get("ranges", [])

    # 累積輸出偏移
    out_words = []
    offset = 0.0
    for rng in ranges:
        src_id = rng["source"]
        r_start, r_end = float(rng["start"]), float(rng["end"])
        abspath = sources.get(src_id, src_id)  # 容錯：找不到就當它本身是路徑
        words = load_words(transcripts_dir, abspath)
        for w in words:
            ws, we = float(w["start"]), float(w["end"])
            # 只收落在此 range 內的字（跨剪點被切掉的丟棄）
            if ws >= r_start and we <= r_end:
                out_words.append({
                    "text": (w.get("text") or "").strip(),
                    "out_start": round(offset + (ws - r_start), 3),
                    "out_end": round(offset + (we - r_start), 3),
                    "source": src_id,
                    "beat": rng.get("beat"),
                })
        offset += (r_end - r_start)

    out_words.sort(key=lambda x: x["out_start"])

    # 觸發片語 → 輸出時間點（連續字序列比對）
    beats = []
    norm_seq = [norm(w["text"]) for w in out_words]
    joined = "".join(norm_seq)
    # 建每個字在 joined 字串裡的起始索引，供片語落點反查字
    idx_map, pos = [], 0
    for token in norm_seq:
        idx_map.append(pos)
        pos += len(token)

    for trig in (triggers or []):
        nt = norm(trig)
        at = None
        span = None
        if nt:
            hit = joined.find(nt)
            if hit != -1:
                # 找出涵蓋 hit 的第一個字
                wi = max(i for i, p in enumerate(idx_map) if p <= hit)
                # 找涵蓋片語尾端的字
                end_char = hit + len(nt)
                wj = max(i for i, p in enumerate(idx_map) if p < end_char)
                at = out_words[wi]["out_start"]
                span = [out_words[wi]["out_start"], out_words[wj]["out_end"]]
        beats.append({"label": norm(trig)[:24] or "beat",
                      "trigger": trig, "at": at, "word_span": span})
        status = f"{at}s" if at is not None else "找不到（換更精確片語）"
        print(f"  節拍「{trig}」→ {status}")

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "words_output.json").write_text(
        json.dumps({"words": out_words}, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "beats.json").write_text(
        json.dumps({"beats": beats}, ensure_ascii=False, indent=2), encoding="utf-8")

    total = round(offset, 3)
    print(f"\n✅ 完成：{len(out_words)} 字、{len(beats)} 節拍；輸出時長 ≈ {total}s")
    print(f"   → {out_dir/'words_output.json'}")
    print(f"   → {out_dir/'beats.json'}")
    print("提醒：字卡動畫起點 = beat.at − reveal_duration（payoff 對齊）。")


def main():
    ap = argparse.ArgumentParser(description="video-director 時間軸橋接")
    ap.add_argument("edl", type=Path, help="video-use 的 edl.json 路徑")
    ap.add_argument("--triggers", nargs="*", default=[], help="觸發片語（字卡落點）")
    ap.add_argument("--transcripts-dir", type=Path, default=None,
                    help="字級逐字稿目錄（預設 <edl 目錄>/transcripts）")
    ap.add_argument("-o", "--out", type=Path, default=None,
                    help="輸出目錄（預設 <edl 目錄>/bridge）")
    args = ap.parse_args()

    edl_path = args.edl.resolve()
    if not edl_path.exists():
        sys.exit(f"找不到 EDL：{edl_path}")
    base = edl_path.parent
    transcripts_dir = args.transcripts_dir or (base / "transcripts")
    out_dir = args.out or (base / "bridge")
    build(edl_path, args.triggers, transcripts_dir, out_dir)


if __name__ == "__main__":
    main()
