"""證書與解鎖檢查。

用法：python cert_check.py <專案資料夾> [--html game.html] [--port 8801]
          [--save-key bird-liang-v1] [--cert-key bird-liang-certs]
做法：預先寫入「已通關」的存檔與一筆證書紀錄（key 要與遊戲的 SAVE_KEY／CERT_KEY 一致），
      按「繼續遊戲」進入結局畫面，檢查：
  1. 證書圖產生（data:image/png，寬 1200、高 840），且不是空白圖（像素有足夠變化）
  2. 證書上的稱號文字與紀錄一致（讀 DOM 無法驗圖內文字，故另截圖存 QA/cert.png 供目視）
  3. 「下載證書」按鈕會觸發下載，檔名含學生名字、副檔名 .png
  4. 重新整理後 G.unlocked 為 true（通關過的瀏覽器自動解鎖全部關卡）
  5. 教師密碼：在「關卡一覽」輸入後可解鎖（若遊戲有 #stages／密碼欄，只回報資訊）
  6. 清除證書紀錄後重新整理，G.unlocked 回到 false（確認解鎖來源確實是證書）
不涵蓋：真的玩到結局時的「輸入名字」畫面（需整場自動作答），第 7 節驗收仍要人工或另寫流程測一次。
"""
import argparse, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from _common import LAUNCH_ARGS, Report, serve, utf8_stdout, wait_ready

SEED_JS = """([saveKey, certKey, n, rec]) => {
  localStorage.setItem(saveKey, JSON.stringify({station: n, hp: 100, feathers: [], totalMistakes: 0, cleared: [], unlocked: true}));
  localStorage.setItem(certKey, JSON.stringify([rec]));
  localStorage.setItem('bird-tut', '1');   // 略過教學頁，否則「繼續遊戲」會先顯示教學
}"""


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--html", default="game.html")
    ap.add_argument("--port", type=int, default=8801)
    ap.add_argument("--save-key", default="bird-liang-v1")
    ap.add_argument("--cert-key", default="bird-liang-certs")
    a = ap.parse_args()
    root = Path(a.project).resolve()
    qa = root / "QA"
    qa.mkdir(exist_ok=True)
    R = Report()
    rec = {"name": "測試學生", "grade": "林間自由鳥", "got": 50, "max": 51, "hp": 80, "mistakes": 2,
           "acts": [[15, 15], [15, 15], [15, 15], [5, 6]], "date": "2026 年 10 月 26 日", "ts": int(time.time() * 1000)}
    errors = []

    with serve(root, a.port) as base, sync_playwright() as p:
        br = p.chromium.launch(headless=True, args=LAUNCH_ARGS)
        ctx = br.new_context(viewport={"width": 1280, "height": 720}, accept_downloads=True)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        url = f"{base}/{a.html}"
        pg.goto(url)
        wait_ready(pg)
        nst = pg.evaluate("window.__bird.ST.length")
        pg.evaluate(SEED_JS, [a.save_key, a.cert_key, nst, rec])
        pg.reload()
        wait_ready(pg)

        R.ok(pg.evaluate("window.__bird.G.unlocked") is True, "有證書紀錄時 G.unlocked 應為 true")
        if R.ok(pg.is_visible("#tCont"), "標題畫面沒有「繼續遊戲」按鈕（存檔鍵可能與 --save-key 不符）"):
            pg.click("#tCont")
            try:
                pg.wait_for_selector("#cert:not(.hide)", timeout=15000)
                pg.wait_for_function("document.querySelector('#certImg').naturalWidth>0", timeout=15000)
            except Exception as e:
                R.fails.append(f"證書沒有出現：{e}")
            else:
                info = pg.evaluate("""() => { const i = document.querySelector('#certImg');
                  const c = document.createElement('canvas'); c.width = 120; c.height = 84;
                  const x = c.getContext('2d'); x.drawImage(i, 0, 0, 120, 84);
                  const d = x.getImageData(0, 0, 120, 84).data; const set = new Set();
                  for (let k = 0; k < d.length; k += 4) set.add((d[k] >> 4) + ',' + (d[k + 1] >> 4) + ',' + (d[k + 2] >> 4));
                  return {src: i.src.slice(0, 22), w: i.naturalWidth, h: i.naturalHeight, colors: set.size}; }""")
                R.ok(info["src"].startswith("data:image/png"), f"證書不是 PNG data URL：{info['src']}")
                R.ok((info["w"], info["h"]) == (1200, 840), f"證書尺寸 {info['w']}x{info['h']}，應為 1200x840")
                R.ok(info["colors"] >= 12, f"證書疑似空白（色彩種類只有 {info['colors']}）")
                pg.locator("#certImg").screenshot(path=str(qa / "cert.png"))
                R.notes.append(f"證書截圖：{qa / 'cert.png'}（請目視：名字「{rec['name']}」、稱號「{rec['grade']}」、日期、朱印）")
                try:
                    with pg.expect_download(timeout=8000) as dl:
                        pg.click("#certDl")
                    name = dl.value.suggested_filename
                    R.ok(name.endswith(".png") and rec["name"] in name, f"下載檔名不合預期：{name}")
                except Exception as e:
                    R.fails.append(f"按下載證書沒有觸發下載：{e}")

        # 重新整理後仍解鎖
        pg.reload()
        wait_ready(pg)
        R.ok(pg.evaluate("window.__bird.G.unlocked") is True, "重新整理後解鎖旗標遺失")

        # 清掉證書與存檔，解鎖應消失
        pg.evaluate("([s, c]) => { localStorage.removeItem(s); localStorage.removeItem(c); }", [a.save_key, a.cert_key])
        pg.reload()
        wait_ready(pg)
        R.ok(pg.evaluate("window.__bird.G.unlocked") is False, "清除證書後 G.unlocked 仍為 true，解鎖來源不明")

        # 教師密碼（只回報，因各遊戲 UI 不同）
        has_pw = pg.evaluate("!!document.querySelector('#pw, #teacherPw, input[type=password], input[placeholder*=密碼]')")
        R.notes.append("教師密碼輸入欄：" + ("找到" if has_pw else "未偵測到（請手動確認關卡一覽的密碼流程）"))
        br.close()

    R.fails += [f"pageerror：{e}" for e in errors]
    sys.exit(R.finish())


if __name__ == "__main__":
    main()
