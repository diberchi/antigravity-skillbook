"""課文逐字對照：遊戲內 ST[].text 與課文原文是否一字不差。

用法：python text_check.py <專案資料夾> --source <課文.txt> [--html game.html] [--port 8803]
          [--map "鷹=鹰,昂=昻"] [--keep-punct]
規則：
  - 去掉 <em> 等標籤；預設忽略空白與全部標點（只比文字），--keep-punct 則連標點一起比
  - --map 填「遊戲用字=來源用字」的異體對照（兩邊都先正規化再比），只用於已確認的來源錯字／異體，
    每一組都會在報告中列出，供老師確認
  - 每一站的課文必須能在來源中找到「連續一致」的片段；找不到就列出差異字（遊戲字 ≠ 來源字）
  - 站與站的順序應與來源出現順序一致，否則警告
  - 來源檔請用老師確認的課文（備課檔、課本），不要用 OCR／網路轉貼的檔案當唯一依據
失敗＝有字不同且不在 --map 內。通過仍需老師對 --map 所列各組做最後確認。
"""
import argparse, difflib, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from _common import LAUNCH_ARGS, Report, serve, utf8_stdout, wait_ready

PUNCT = re.compile(r"[\s　，。、；：！？「」『』（）()《》〈〉—－\-–…·,.;:!?\"'‘’“”\[\]【】～~]")


def norm(s, keep_punct, pairs):
    s = re.sub(r"<[^>]+>", "", s)
    if not keep_punct:
        s = PUNCT.sub("", s)
    for game_ch, src_ch in pairs:
        s = s.replace(game_ch, src_ch)
    return s


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--source", required=True)
    ap.add_argument("--html", default="game.html")
    ap.add_argument("--port", type=int, default=8803)
    ap.add_argument("--map", default="")
    ap.add_argument("--keep-punct", action="store_true")
    ap.add_argument("--skip", default="", help="略過的站號（逗號分隔），例如來源檔沒有的序章：0")
    a = ap.parse_args()
    R = Report()
    pairs = [tuple(x.split("=", 1)) for x in a.map.split(",") if "=" in x]
    src_raw = Path(a.source).read_text(encoding="utf-8", errors="replace")
    src = norm(src_raw, a.keep_punct, [])
    pairs_game = pairs  # 遊戲字 → 來源字

    with serve(a.project, a.port) as base, sync_playwright() as p:
        br = p.chromium.launch(headless=True, args=LAUNCH_ARGS)
        pg = br.new_page()
        pg.goto(f"{base}/{a.html}")
        wait_ready(pg)
        stations = pg.evaluate("window.__bird.ST.map(s => ({id: s.id, name: s.name, text: s.text || ''}))")
        br.close()

    last = -1
    skip = {int(v) for v in a.skip.split(',') if v.strip()}
    for st in stations:
        if st['id'] in skip:
            R.notes.append(f"略過第{st['id']}站〈{st['name']}〉（請另行對照課本）")
            continue
        t = norm(st["text"], a.keep_punct, pairs_game)
        if not t:
            R.fails.append(f"第{st['id']}站〈{st['name']}〉沒有課文")
            continue
        pos = src.find(t)
        if pos >= 0:
            if pos < last:
                R.warns.append(f"第{st['id']}站〈{st['name']}〉在來源中的位置早於前一站，順序可能不對")
            last = max(last, pos)
            continue
        sm = difflib.SequenceMatcher(None, src, t, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size >= 3]
        if not blocks:
            R.fails.append(f"第{st['id']}站〈{st['name']}〉在來源中找不到任何對應片段：{t[:20]}…")
            continue
        s0 = blocks[0].a - blocks[0].b
        seg = src[max(0, s0): max(0, s0) + len(t) + 6]
        diffs = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, seg, t, autojunk=False).get_opcodes():
            if tag != "equal":
                diffs.append(f"來源「{seg[i1:i2]}」↔ 遊戲「{t[j1:j2]}」")
        diffs = [d for d in diffs if not d.endswith("遊戲「」")]   # 來源尾端多出的字不算差異
        detail = "；".join(diffs[:6]) if diffs else "找不到連續一致片段"
        R.fails.append(f"第{st['id']}站〈{st['name']}〉與來源不一致：{detail}")

    if pairs:
        R.notes.append("使用了異體字對照（請老師確認）：" + "、".join(f"遊戲「{g}」＝來源「{s}」" for g, s in pairs))
    R.notes.append(f"共比對 {len(stations)} 站；來源 {len(src)} 字（已{'保留' if a.keep_punct else '忽略'}標點）")
    sys.exit(R.finish())


if __name__ == "__main__":
    main()
