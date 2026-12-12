"""觸控搖桿與行動版版面檢查（以 CDP 送真實 touch 事件）。

用法：python touch_check.py <專案資料夾> [--html game.html] [--port 8802] [--station 7]
          [--pad "#pad"] [--knob "#padKnob"]
做法：手機模擬（has_touch、is_mobile、375x812，再轉橫向 812x375），隱藏標題與載入遮罩，
      切到 --station 指定的站（預設第 7 站：非第一幕，不受守衛距離限制），G.mode='explore'。
檢查：
  1. (pointer:coarse) 成立，搖桿 #pad 可見且完整在視窗內
  2. 推到底：1 秒內移動距離 ≥ 1.5 m（設計速度 3 m/s）
  3. 推一半：移動距離明顯小於推到底（類比，比例 < 0.8）
  4. 放開：JOY 歸零、搖桿鈕 transform 清空、之後不再移動
  5. 在畫面（非搖桿區）拖曳 → P.yaw 改變
  6. 版面：--appH 已設定且 ≈ 視窗高度；document 沒有垂直捲動（無下方黑色區塊）
  7. 轉橫向後 6 再檢查一次，搖桿仍在視窗內
不涵蓋：真機 iPad Safari 工具列收放；這項仍須在真機確認。
"""
import argparse, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from _common import LAUNCH_ARGS, Report, serve, utf8_stdout, wait_ready


def touch(cdp, kind, x=None, y=None):
    pts = [] if kind == "touchEnd" else [{"x": x, "y": y, "id": 1}]
    cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": pts})


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--html", default="game.html")
    ap.add_argument("--port", type=int, default=8802)
    ap.add_argument("--station", type=int, default=7)
    ap.add_argument("--pad", default="#pad")
    ap.add_argument("--knob", default="#padKnob")
    a = ap.parse_args()
    root = Path(a.project).resolve()
    qa = root / "QA"
    qa.mkdir(exist_ok=True)
    R = Report()
    errors = []

    with serve(root, a.port) as base, sync_playwright() as p:
        br = p.chromium.launch(headless=True, args=LAUNCH_ARGS)
        ctx = br.new_context(viewport={"width": 375, "height": 812}, has_touch=True, is_mobile=True, device_scale_factor=2)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        cdp = ctx.new_cdp_session(pg)
        pg.goto(f"{base}/{a.html}")
        wait_ready(pg)
        R.ok(pg.evaluate("matchMedia('(pointer:coarse)').matches"), "(pointer:coarse) 不成立，搖桿不會顯示")
        # 進入可移動狀態（不走標題與教學）
        pg.evaluate("""(n) => { for (const id of ['title', 'loading', 'tut']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; }
          const B = window.__bird; B.showGameUI(); B.placeWorld(n); B.G.station = n; B.G.mode = 'explore'; }""", a.station)
        pg.wait_for_timeout(600)

        def pad_box():
            return pg.evaluate("(s) => { const r = document.querySelector(s).getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height, vw: innerWidth, vh: innerHeight}; }", a.pad)

        def layout_checks(tag):
            b = pad_box()
            R.ok(b["w"] > 0 and b["x"] >= 0 and b["y"] >= 0 and b["x"] + b["w"] <= b["vw"] + 1 and b["y"] + b["h"] <= b["vh"] + 1,
                 f"[{tag}] 搖桿超出視窗：{b}")
            L = pg.evaluate("""() => ({appH: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--appH')), ih: innerHeight,
                sh: document.documentElement.scrollHeight, bh: document.body.scrollHeight})""")
            R.ok(abs(L["appH"] - L["ih"]) <= 2, f"[{tag}] --appH={L['appH']} 與視窗高度 {L['ih']} 不符（下方可能出現黑區）")
            R.ok(max(L["sh"], L["bh"]) <= L["ih"] + 1, f"[{tag}] 頁面可垂直捲動（scrollHeight {max(L['sh'], L['bh'])} > {L['ih']}）")
            return b

        b = layout_checks("直向")
        cx, cy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
        pg.screenshot(path=str(qa / "touch-portrait.png"))

        def pos():
            return pg.evaluate("(() => { const P = window.__bird.P; return [P.pos.x, P.pos.z, P.yaw]; })()")

        def reset():
            pg.evaluate("(n) => { const B = window.__bird; B.placeWorld(n); B.G.mode = 'explore'; }", a.station)
            pg.wait_for_timeout(300)

        def push(dy, ms=1000):
            reset()   # 每次從出生點起算，避免撞到活動範圍邊界
            p0 = pos()
            touch(cdp, "touchStart", cx, cy)
            touch(cdp, "touchMove", cx, cy + dy)
            pg.wait_for_timeout(ms)
            knob = pg.evaluate("(s) => document.querySelector(s).style.transform", a.knob)
            p1 = pos()
            touch(cdp, "touchEnd")
            pg.wait_for_timeout(200)
            return ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** .5, knob

        # 先轉向，避免正前方是牆；yaw 不影響距離量測
        full, knob_full = push(-60)
        R.ok(bool(knob_full), "按住搖桿時，搖桿鈕沒有位移（style.transform 為空）")
        R.ok(full >= 1.5, f"推到底 1 秒只移動 {full:.2f} m（應 ≥ 1.5）；若被牆擋住請換 --station")
        half, _ = push(-22)
        if full > 0:
            R.ok(half < full * .8, f"推一半（{half:.2f} m）與推到底（{full:.2f} m）差不多，不像類比搖桿")
        R.notes.append(f"移動距離：推到底 {full:.2f} m、推一半 {half:.2f} m")

        # 放開後不再移動
        rel_knob = pg.evaluate("(s) => document.querySelector(s).style.transform", a.knob)
        R.ok(rel_knob in ("", "none"), f"放開後搖桿鈕沒有回正：{rel_knob}")
        p0 = pos()
        pg.wait_for_timeout(600)
        p1 = pos()
        R.ok(abs(p1[0] - p0[0]) + abs(p1[1] - p0[1]) < 0.02, "放開搖桿後角色仍在移動")
        R.ok(pg.evaluate("(() => { const j = window.__bird.JOY; return j ? (j.x === 0 && j.y === 0) : true; })()"), "放開後 JOY 未歸零")

        # 拖曳畫面轉視角（從畫面上方，避開搖桿區）
        y0 = pos()[2]
        touch(cdp, "touchStart", 200, 220)
        for i in range(1, 7):
            touch(cdp, "touchMove", 200 + i * 20, 220)
            pg.wait_for_timeout(30)
        touch(cdp, "touchEnd")
        pg.wait_for_timeout(150)
        R.ok(abs(pos()[2] - y0) > 0.1, "在畫面拖曳後視角（yaw）沒有改變")

        # 橫向
        pg.set_viewport_size({"width": 812, "height": 375})
        pg.wait_for_timeout(1800)
        layout_checks("橫向")
        pg.screenshot(path=str(qa / "touch-landscape.png"))
        R.notes.append(f"截圖：{qa / 'touch-portrait.png'}、{qa / 'touch-landscape.png'}（請目視：搖桿位置、無黑邊、HUD 不遮擋）")
        br.close()

    R.fails += [f"pageerror：{e}" for e in errors]
    sys.exit(R.finish())


if __name__ == "__main__":
    main()
