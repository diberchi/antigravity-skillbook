"""教學 3D 遊戲品質檢查（資料 + 載入 + 檔案大小）。

用法：python quality_check.py <專案資料夾> [--html game.html] [--port 8799] [--headed]
需要：pip install playwright && playwright install chromium
檢查項目（有失敗會列出並以 exit code 1 結束）：
  1. 頁面載入無 pageerror／console error，#loading 變 done，window.__bird 存在
  2. ST：id = 索引、課文非空、題號連續、題數與關數
  3. 各題型欄位完整與答案合法（見 references/data-schema.md）
  4. choice 正解位置 A–D 分布（每格 15%～35%）
  5. 題型多樣、同關不連續 3 題同題型
  6. 引用的圖片／音檔存在；glb 單檔 < 1 MB；models.js 不比 glb 舊
  7. localStorage 可讀寫
"""
import argparse, functools, http.server, json, socketserver, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

CHECK_JS = r"""
() => {
  const B = window.__bird, ST = B.ST, errs = [], warn = [];
  const E = m => errs.push(m), W = m => warn.push(m);
  let no = 0, levels = 0; const choices = [], typeCount = {}, files = new Set();
  ST.forEach((s, i) => {
    if (s.id !== i) E(`ST[${i}].id=${s.id} 不等於索引`);
    if (!s.text || !s.text.trim()) E(`第${i}站 缺 text`);
    if (!s.name) E(`第${i}站 缺 name`);
    if (!s.steps) { if (s.kind !== 'story') E(`第${i}站 沒有 steps 也不是 story`); return; }
    levels++;
    for (const k of ['quest', 'obj', 'prompt', 'target', 'para']) if (!s[k]) E(`第${i}站 缺 ${k}`);
    if (s.act === 1 && !s.area) E(`第${i}站 缺 area（第一幕用站內 area，其餘幕用世界 area）`);
    if (s.steps.length < 2 || s.steps.length > 4) W(`第${i}站 題數 ${s.steps.length}（建議 2～3）`);
    let run = 1;
    s.steps.forEach((q, j) => {
      const t = q.type, tag = `第${i}站第${j + 1}題(${t})`;
      typeCount[t] = (typeCount[t] || 0) + 1;
      if (j && s.steps[j - 1].type === t) { run++; if (run >= 3) W(`${tag} 同關連續 3 題同題型`); } else run = 1;
      if (q.no !== ++no) E(`${tag} 題號 ${q.no} 不連續（應為 ${no}）`);
      for (const k of ['level', 'q', 'hint']) if (!q[k]) E(`${tag} 缺 ${k}`);
      if (!['擷取訊息', '推論', '詮釋', '統整', '評鑑'].includes(q.level)) E(`${tag} level「${q.level}」不在 PIRLS 層次清單`);
      if (q.hint && /答案是|正確答案/.test(q.hint)) W(`${tag} hint 疑似直接給答案`);
      const has = (a, v) => a && a.includes(v);
      if (t === 'choice') {
        if (!q.options || q.options.length !== 4) E(`${tag} options 應為 4 個`);
        else if (!(q.answer >= 0 && q.answer < 4)) E(`${tag} answer 超出範圍`);
        else {
          choices.push(q);
          const L = q.options.map(o => o.length), a = L[q.answer];
          if (a === Math.max(...L) && L.filter(x => x === a).length === 1 && a - Math.min(...L) > 6) W(`${tag} 正解明顯最長`);
        }
      } else if (t === 'tf') { if (typeof q.answer !== 'boolean') E(`${tag} answer 應為 boolean`); }
      else if (t === 'multi') { if (!Array.isArray(q.answer) || !q.options || q.answer.some(x => x >= q.options.length)) E(`${tag} multi 答案不合法`); }
      else if (t === 'fill') {
        if ((q.sentence || '').split('＿').length !== 2) E(`${tag} sentence 需恰有 1 個「＿」`);
        if (!has(q.tiles, q.answer)) E(`${tag} answer 不在 tiles`);
      } else if (t === 'match') {
        const ids = (q.cards || []).map(c => typeof c === 'string' ? c : c.id);
        if (!ids.length || ids.some(c => !(c in (q.answer || {})))) E(`${tag} cards 與 answer 不對應`);
        if (Object.values(q.answer || {}).some(z => !has(q.zones, z))) E(`${tag} answer 的框不在 zones`);
        (q.cards || []).forEach(c => { if (c.sound && c.sound.startsWith('clip:')) files.add(`audio/${c.sound.slice(5)}.mp3`); });
      } else if (t === 'order') {
        if (!q.items || q.items.length < 2 || !q.labels || q.labels.length !== 2) E(`${tag} order 需 items 與 labels[2]`);
      } else if (t === 'slider') { /* 判定區間固定，無資料欄位 */ }
      else if (t === 'imgchoice') {
        if (!q.options || q.options.length !== 4) E(`${tag} 需 4 張圖`);
        else q.options.forEach(o => { if (!o.img || !o.cap) E(`${tag} 圖片缺 img/cap`); else files.add(o.img); });
        if (!(q.answer >= 0 && q.answer < 4)) E(`${tag} answer 超出範圍`);
      } else if (t === 'imgmatch') {
        if (!q.cards || q.cards.length !== 4 || !q.zones || q.zones.length !== 2) E(`${tag} 需 4 張圖 2 個框`);
        else {
          q.cards.forEach(c => files.add(c.img));
          if (Object.values(q.answer || {}).some(id => !q.cards.some(c => c.id === id))) E(`${tag} answer 指向不存在的圖`);
        }
      } else E(`${tag} 未知題型`);
    });
  });
  const pos = [0, 0, 0, 0];
  choices.forEach(q => { if (q.pos == null) E(`choice 缺 pos（第${q.no}題）`); else pos[q.pos]++; });
  if (choices.length >= 8) pos.forEach((n, k) => {
    const r = n / choices.length;
    if (r < .15 || r > .35) E(`choice 正解位置 ${'ABCD'[k]} 占 ${(r * 100).toFixed(0)}%（應 15%～35%）`);
  });
  if (Object.keys(typeCount).length < 5) W(`只用了 ${Object.keys(typeCount).length} 種題型（建議 ≥5）`);
  return {errs, warn, summary: {stations: ST.length, levels, questions: no, typeCount, choicePos: pos}, files: [...files]};
}
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--html", default="game.html")
    ap.add_argument("--port", type=int, default=8799)
    ap.add_argument("--headed", action="store_true")
    a = ap.parse_args()
    root = Path(a.project).resolve()
    fails, warns = [], []

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kw):
            super().__init__(*args, directory=str(root), **kw)

        def log_message(self, *args, **kw):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.TCPServer(("127.0.0.1", a.port), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    page_errors, console_errors, res = [], [], None
    with sync_playwright() as p:
        br = p.chromium.launch(headless=not a.headed,
                               args=["--use-angle=d3d11", "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"])
        pg = br.new_page(viewport={"width": 1280, "height": 720})
        pg.on("pageerror", lambda e: page_errors.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and console_errors.append(m.text))
        pg.goto(f"http://127.0.0.1:{a.port}/{a.html}")
        try:
            pg.wait_for_function("document.querySelector('#loading')?.classList.contains('done') && window.__bird", timeout=90000)
            res = pg.evaluate(CHECK_JS)
            fails += res["errs"]
            warns += res["warn"]
            ok = pg.evaluate("(()=>{try{localStorage.setItem('__qc','1');const r=localStorage.getItem('__qc')==='1';localStorage.removeItem('__qc');return r}catch(e){return false}})()")
            if not ok:
                fails.append("localStorage 不可用")
        except Exception as e:
            fails.append(f"載入逾時或缺 window.__bird：{e}")
        br.close()
    srv.shutdown()
    fails += [f"pageerror：{e}" for e in page_errors]
    fails += [f"console error：{e}" for e in console_errors if "favicon" not in e]

    if res:
        for f in res["files"]:
            if not (root / f).exists():
                fails.append(f"引用的檔案不存在：{f}")
    glbs = list((root / "models").glob("*.glb"))
    for g in glbs:
        kb = g.stat().st_size / 1024
        if kb > 1024:
            fails.append(f"{g.name} {kb:.0f} KB 超過 1 MB")
    mj = root / "models" / "models.js"
    if glbs and mj.exists() and max(g.stat().st_mtime for g in glbs) > mj.stat().st_mtime:
        fails.append("有 glb 比 models.js 新，請重跑 tools/pack_models.py")

    if res:
        print("摘要：", json.dumps(res["summary"], ensure_ascii=False))
    for w in warns:
        print("警告：", w)
    for f in fails:
        print("失敗：", f)
    print("結果：", "通過" if not fails else f"{len(fails)} 項失敗")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
